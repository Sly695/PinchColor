import {
  Canvas,
  ColorMatrix,
  FractalNoise,
  Group,
  matchFont,
  PaintStyle,
  Path,
  Picture,
  Rect,
  Skia,
  useImage,
  type SkPath,
  type SkPicture,
} from '@shopify/react-native-skia';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Platform, StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import {
  GestureDetector,
  usePanGesture,
  usePinchGesture,
  useSimultaneousGestures,
  useTapGesture,
} from 'react-native-gesture-handler';
import Animated, {
  Easing,
  useAnimatedReaction,
  useAnimatedStyle,
  useDerivedValue,
  useSharedValue,
  withDelay,
  withTiming,
  type SharedValue,
} from 'react-native-reanimated';
import { scheduleOnRN } from 'react-native-worklets';
import type { Region, RegionsFile } from '../data/types';
import { feelFill, HATCH_PART } from '../lib/feel';
import { hitTest, useRegionPaths } from '../lib/paths';
import type { Coloring } from '../lib/progress';
import { colors, radius } from '../theme';
import { ZoomControl } from './ZoomControl';

const MIN_ZOOM = 0.25; // 25 % : dessin au quart de la taille « œuvre entière à l'écran » (100 %)
const MAX_ZOOM = 16; // 1600 %
const KEEP_VISIBLE = 80; // px du dessin toujours visibles, pour ne jamais le perdre
const MARGIN = 24; // marge autour du dessin à 100 %
const ANIM = { duration: 220 };
const NUMBER_MIN_PT = 7; // un numéro plus petit que ça à l'écran est caché…
const NUMBER_FADE_PT = 4; // … et apparaît en fondu sur cette plage
const ZOOM_UI_LINGER = 1600; // ms pendant lesquelles la commande de zoom reste visible après un zoom

/** Position libre, avec une seule règle : garder au moins KEEP_VISIBLE px du dessin à l'écran. */
function clampAxis(t: number, s: number, img: number, view: number) {
  'worklet';
  const content = img * s;
  const keep = Math.min(KEEP_VISIBLE, content);
  return Math.min(Math.max(t, keep - content), view - keep);
}

function paint(color: string, stroke = false) {
  const p = Skia.Paint();
  p.setAntiAlias(true);
  p.setColor(Skia.Color(color));
  if (stroke) {
    p.setStyle(PaintStyle.Stroke);
    p.setStrokeWidth(0); // « hairline » : 1 pixel écran quel que soit le zoom
  }
  return p;
}

type Props = {
  data: RegionsFile;
  /** Trait de l'artiste (PNG transparent), superposé aux cases. */
  lineart?: number;
  /** Cases déjà remplies. */
  coloring: Coloring;
  /** Numéro de couleur choisi. */
  selected: number;
  /** Tap sur une case encore blanche. Renvoie true si elle est remplie (bon numéro). */
  onTapRegion: (region: Region) => boolean;
  /** L'encre d'une case vient de sécher : fin de son animation (ou animation écourtée). */
  onFillDone?: (region: Region) => void;
};

// --- Remplissage au feutre ---------------------------------------------------
// Une case touchée se remplit toute seule en hachures de feutre : des traits droits de
// largeur constante, en zigzag, qui partent du côté touché. L'encre est un peu
// transparente et se mélange en « multiply » : là où deux traits se chevauchent, elle
// fonce, comme un vrai feutre. Puis l'encre « sèche » : la case prend sa couleur unie.
// Tout est découpé à la forme de la case (jamais de débord).

type FeltSegment = { path: SkPath; from: number; len: number };
type FillAnim = { key: number; index: number; color: string; ms: number; segments: FeltSegment[]; total: number; width: number };

const FELT_WIDTH_PT = 15; // largeur de la pointe à l'écran
const FELT_SPACING_PT = 10; // écart entre deux traits : ils se chevauchent d'un tiers
const FELT_MAX_STROKES = 22;
const FELT_INK = 0.78; // opacité de l'encre d'un seul trait
const HATCH_END = HATCH_PART; // part de l'animation consacrée aux hachures, le reste : l'encre sèche (en silence)
const MAX_ANIMS = 6; // au-delà, les plus anciennes finissent d'un coup
const QUICK_TAP_MS = 300; // taps plus rapprochés : animations raccourcies, l'app suit la main

/**
 * Les traits de feutre qui couvrent le rectangle `b` (coordonnées image), à l'échelle
 * `scale` (pt écran par px image) : des traits de taille naturelle quel que soit le zoom.
 * Diagonale « / » pour une case trapue, dans le sens de la longueur pour une case allongée.
 */
function feltStrokes(b: { x: number; y: number; width: number; height: number }, tapX: number, tapY: number, scale: number) {
  const long = Math.max(b.width, b.height);
  const short = Math.min(b.width, b.height);
  const deg = (Math.random() - 0.5) * 12;
  const angle = long > short * 2.6 ? ((b.width >= b.height ? 0 : 90) + deg / 2) * (Math.PI / 180) : (-55 + deg) * (Math.PI / 180);
  const dx = Math.cos(angle);
  const dy = Math.sin(angle);
  const nx = -dy;
  const ny = dx;

  // étendue de la case en travers des traits
  const corners = [
    [b.x, b.y],
    [b.x + b.width, b.y],
    [b.x, b.y + b.height],
    [b.x + b.width, b.y + b.height],
  ];
  const offs = corners.map(([x, y]) => x * nx + y * ny);
  const nMin = Math.min(...offs);
  const extent = Math.max(...offs) - nMin;
  let spacing = FELT_SPACING_PT / scale;
  let count = Math.ceil(extent / spacing);
  if (count > FELT_MAX_STROKES || count < 2) {
    count = Math.min(FELT_MAX_STROKES, Math.max(2, count));
    spacing = extent / count;
  }
  const width = Math.max(spacing * 1.5, Math.min(FELT_WIDTH_PT / scale, spacing * 2.2));
  const fromEnd = tapX * nx + tapY * ny > nMin + extent / 2; // on commence du côté du doigt
  const pad = width * 0.3;

  const segments: FeltSegment[] = [];
  let total = 0;
  for (let i = 0; i < count; i++) {
    const k = fromEnd ? count - 1 - i : i;
    const off = nMin + spacing * (k + 0.5) + (Math.random() - 0.5) * spacing * 0.3;
    const cx = nx * off;
    const cy = ny * off;
    // portion de la droite qui traverse le rectangle (élargi de `pad`)
    let lo = -Infinity;
    let hi = Infinity;
    for (const [c, d, a0, a1] of [
      [cx, dx, b.x - pad, b.x + b.width + pad],
      [cy, dy, b.y - pad, b.y + b.height + pad],
    ]) {
      if (Math.abs(d) < 1e-6) {
        if (c < a0 || c > a1) lo = Infinity;
        continue;
      }
      const s1 = (a0 - c) / d;
      const s2 = (a1 - c) / d;
      lo = Math.max(lo, Math.min(s1, s2));
      hi = Math.min(hi, Math.max(s1, s2));
    }
    if (!(hi > lo)) continue;
    // la main dépasse ou s'arrête un peu court, et le trait penche légèrement
    lo += (Math.random() - 0.5) * width * 0.4;
    hi += (Math.random() - 0.5) * width * 0.4;
    const [s0, s1] = i % 2 === 0 ? [lo, hi] : [hi, lo];
    const lean = (Math.random() - 0.5) * spacing * 0.35;
    const ax = cx + dx * s0;
    const ay = cy + dy * s0;
    const bx = cx + dx * s1 + nx * lean;
    const by = cy + dy * s1 + ny * lean;
    const bow = (Math.random() - 0.5) * spacing * 0.3; // un trait à main levée n'est jamais tout droit
    const p = Skia.PathBuilder.Make();
    p.moveTo(ax, ay);
    p.quadTo((ax + bx) / 2 + nx * bow, (ay + by) / 2 + ny * bow, bx, by);
    const len = Math.hypot(bx - ax, by - ay);
    segments.push({ path: p.detach(), from: total, len });
    total += len + spacing * 0.8; // petit temps mort au demi-tour de la pointe
  }
  return { segments, total, width };
}

/** Un trait de feutre qui se dessine quand la pointe passe dessus. */
function FeltStroke({ seg, t, total, width, color }: { seg: FeltSegment; t: SharedValue<number>; total: number; width: number; color: string }) {
  const end = useDerivedValue(() => Math.min(1, Math.max(0, ((Math.min(1, t.value / HATCH_END) * total - seg.from) / seg.len))));
  const opacity = useDerivedValue(() => (end.value > 0 ? FELT_INK : 0));
  return (
    <Path
      path={seg.path}
      style="stroke"
      strokeWidth={width}
      strokeCap="round"
      color={color}
      end={end}
      opacity={opacity}
      blendMode="multiply"
    />
  );
}

function FillAnimation({ anim, clip, onDone }: { anim: FillAnim; clip: SkPath; onDone: (key: number) => void }) {
  const t = useSharedValue(0);
  useEffect(() => {
    // la pointe va à vitesse régulière, à peine plus lente au départ
    t.value = withTiming(1, { duration: anim.ms, easing: Easing.bezier(0.3, 0.05, 0.7, 1) });
    const id = setTimeout(() => onDone(anim.key), anim.ms + 40);
    return () => clearTimeout(id);
  }, [anim.key, anim.ms, onDone, t]);
  // l'encre sèche : la couleur unie recouvre les hachures, sans saut avec la couche figée
  const dry = useDerivedValue(() => Math.min(1, Math.max(0, (t.value - HATCH_END) / (1 - HATCH_END))));
  return (
    <Group clip={clip}>
      {anim.segments.map((s, i) => (
        <FeltStroke key={i} seg={s} t={t} total={anim.total} width={anim.width} color={anim.color} />
      ))}
      <Path path={clip} color={anim.color} opacity={dry} />
    </Group>
  );
}

// --- Numéros ------------------------------------------------------------------
// Regroupés par taille : chaque groupe est une image figée qui apparaît en fondu
// quand ses chiffres deviennent assez grands à l'écran.

function NumberLayer({ picture, size, scale }: { picture: SkPicture; size: number; scale: SharedValue<number> }) {
  const opacity = useDerivedValue(() =>
    Math.min(1, Math.max(0, (size * scale.value - NUMBER_MIN_PT) / NUMBER_FADE_PT)),
  );
  return (
    <Group opacity={opacity}>
      <Picture picture={picture} />
    </Group>
  );
}

const FONT_FAMILY = Platform.select({ ios: 'Helvetica Neue', default: 'sans-serif' });

export function ColoringCanvas({ data, lineart, coloring, selected, onTapRegion, onFillDone }: Props) {
  const paths = useRegionPaths(data);
  const lineImage = useImage(lineart ?? null);
  const bounds = useMemo(() => Skia.XYWHRect(0, 0, data.width, data.height), [data]);

  // --- Couches figées (SkPicture) -----------------------------------------
  // Recalculées seulement quand une case est remplie ou que la couleur change.
  // Pendant un geste, Skia ne fait que déplacer ces images : le zoom reste fluide.

  const [anims, setAnims] = useState<FillAnim[]>([]);
  // cases en cours d'animation : encore blanches dans la couche figée
  const animating = useMemo(() => new Set(anims.map((a) => data.regions[a.index].id)), [anims, data]);
  // copie synchrone de la liste (pour savoir quelles animations écourter) et dernier rappel
  const animsRef = useRef<FillAnim[]>([]);
  const onFillDoneRef = useRef(onFillDone);
  useEffect(() => {
    onFillDoneRef.current = onFillDone;
  }, [onFillDone]);
  const endAnim = useMemo(
    () => (key: number) => {
      const done = animsRef.current.find((a) => a.key === key);
      animsRef.current = animsRef.current.filter((a) => a.key !== key);
      setAnims(animsRef.current);
      if (done) onFillDoneRef.current?.(data.regions[done.index]);
    },
    [data],
  );
  const lastTap = useRef(0);

  // Couche 1 : les remplissages.
  const fillPicture = useMemo<SkPicture>(() => {
    const rec = Skia.PictureRecorder();
    const c = rec.beginRecording(bounds);
    const fill = paint('#FFFFFF');
    // Chaque case déborde d'un pixel écran sous ses voisines (contour « hairline » de sa
    // couleur) : sans ça, l'anticrénelage laisse un fin liseré clair là où deux cases se
    // touchent sans trait noir par-dessus.
    const seam = paint('#FFFFFF', true);
    data.regions.forEach((r, i) => {
      const color = animating.has(r.id) ? '#FFFFFF' : (coloring[r.id] ?? '#FFFFFF');
      fill.setColor(Skia.Color(color));
      seam.setColor(Skia.Color(color));
      c.drawPath(paths[i], fill);
      c.drawPath(paths[i], seam);
    });
    return rec.finishRecordingAsPicture();
  }, [data, paths, coloring, animating, bounds]);

  // Couche 2 : surbrillance des cases à remplir avec la couleur choisie.
  const highlightPicture = useMemo<SkPicture>(() => {
    const rec = Skia.PictureRecorder();
    const c = rec.beginRecording(bounds);
    const hex = data.palette[selected];
    if (hex) {
      const p = paint(hex);
      p.setAlphaf(0.28);
      data.regions.forEach((r, i) => {
        if (r.color === selected && !coloring[r.id]) c.drawPath(paths[i], p);
      });
    }
    return rec.finishRecordingAsPicture();
  }, [data, paths, coloring, selected, bounds]);

  // Couche 3 : contours des cases + trait de l'artiste (ne change jamais).
  const linePicture = useMemo<SkPicture>(() => {
    const rec = Skia.PictureRecorder();
    const c = rec.beginRecording(bounds);
    const outline = paint(lineart ? '#B8B8B8' : colors.outline, true);
    paths.forEach((p) => c.drawPath(p, outline));
    if (lineImage) {
      c.drawImageRect(lineImage, Skia.XYWHRect(0, 0, lineImage.width(), lineImage.height()), bounds, paint('#000000'));
    }
    return rec.finishRecordingAsPicture();
  }, [paths, lineart, lineImage, bounds]);

  // Couche 4 : les numéros des cases encore blanches, par taille (pas de 2 px).
  const numberLayers = useMemo(() => {
    const groups = new Map<number, Region[]>();
    for (const r of data.regions) {
      if (coloring[r.id] || r.label.size <= 0) continue;
      const k = Math.max(2, Math.round(r.label.size / 2) * 2);
      const g = groups.get(k);
      if (g) g.push(r);
      else groups.set(k, [r]);
    }
    const normal = paint(colors.number);
    const strong = paint(colors.ink);
    return [...groups.entries()].map(([size, regions]) => {
      const font = matchFont({ fontFamily: FONT_FAMILY, fontSize: size, fontWeight: '600' });
      const rec = Skia.PictureRecorder();
      const c = rec.beginRecording(bounds);
      for (const r of regions) {
        const text = String(r.color);
        const w = font.measureText(text).width;
        c.drawText(text, r.label.x - w / 2, r.label.y + size * 0.36, r.color === selected ? strong : normal, font);
      }
      return { size, picture: rec.finishRecordingAsPicture() };
    });
  }, [data, coloring, selected, bounds]);

  // --- Transformation écran = translate + scale × image --------------------
  const scale = useSharedValue(1);
  const fitScale = useSharedValue(1); // échelle « 100 % » : dessin entier à l'écran
  const tx = useSharedValue(0);
  const ty = useSharedValue(0);
  const viewW = useSharedValue(0);
  const viewH = useSharedValue(0);

  // Taille de la zone, côté JS. Le cadrage se calcule à partir d'elle, et non en relisant
  // viewW/viewH : relire une valeur partagée juste après l'avoir écrite n'est pas fiable
  // côté JS (le cadrage ratait, l'œuvre restait à l'échelle 1 : trop zoomée).
  const layout = useRef({ w: 0, h: 0 });

  /** Échelle et position qui montrent l'œuvre entière, centrée, dans une zone w × h. */
  const fitFor = (w: number, h: number) => {
    // la palette recouvre le bas de la zone (ses coins arrondis) : on centre dans la partie visible
    const visibleH = h - radius.lg;
    const s = Math.min((w - MARGIN * 2) / data.width, (visibleH - MARGIN * 2) / data.height);
    return { s, x: (w - data.width * s) / 2, y: (visibleH - data.height * s) / 2 };
  };
  const fit = () => fitFor(layout.current.w, layout.current.h);

  // Le dessin n'est montré qu'une fois cadré : jamais d'image décalée ou trop zoomée au chargement.
  const [ready, setReady] = useState(false);
  // Tant que l'utilisateur n'a pas zoomé ni déplacé, chaque changement de taille de la
  // zone (transition d'écran, palette qui s'affiche…) recadre l'œuvre entière, centrée.
  const touched = useSharedValue(false);

  // Filet de sécurité : si le cadrage n'a pas pu se faire, on montre quand même le dessin.
  useEffect(() => {
    if (ready) return;
    const id = setTimeout(() => setReady(true), 400);
    return () => clearTimeout(id);
  }, [ready]);

  const onLayout = (e: LayoutChangeEvent) => {
    const { width: w, height: h } = e.nativeEvent.layout;
    layout.current = { w, h };
    viewW.value = w;
    viewH.value = h;
    const f = fitFor(w, h);
    if (!(f.s > 0) || !Number.isFinite(f.s)) return; // zone pas encore mesurée : on attend la suivante
    fitScale.value = f.s;
    if (!touched.value || !ready) {
      scale.value = f.s;
      tx.value = f.x;
      ty.value = f.y;
    }
    if (!ready) setReady(true);
  };

  const recenter = () => {
    const f = fit();
    if (!(f.s > 0)) return;
    scale.value = withTiming(f.s, ANIM);
    tx.value = withTiming(f.x, ANIM);
    ty.value = withTiming(f.y, ANIM);
  };

  // --- Commande de zoom : visible seulement pendant qu'on zoome ---------------
  const zoomUi = useSharedValue(0);
  const [zoomUiOn, setZoomUiOn] = useState(false);
  const showZoomUi = () => {
    'worklet';
    touched.value = true;
    zoomUi.value = withTiming(1, { duration: 150 });
  };
  const hideZoomUiLater = () => {
    'worklet';
    zoomUi.value = withDelay(ZOOM_UI_LINGER, withTiming(0, { duration: 300 }));
  };
  useAnimatedReaction(
    () => zoomUi.value > 0.05,
    (on, prev) => {
      if (on !== prev) scheduleOnRN(setZoomUiOn, on);
    },
  );
  const zoomUiStyle = useAnimatedStyle(() => ({
    opacity: zoomUi.value,
    transform: [{ translateX: (1 - zoomUi.value) * 16 }],
  }));

  /** Zoom (1 = 100 %) autour du centre de l'écran : utilisé par la réglette et les boutons. */
  const zoomTo = (z: number, animated: boolean) => {
    'worklet';
    const s = Math.min(Math.max(z, MIN_ZOOM), MAX_ZOOM) * fitScale.value;
    const cx = viewW.value / 2;
    const cy = viewH.value / 2;
    const k = s / scale.value;
    const nx = clampAxis(cx - (cx - tx.value) * k, s, data.width, viewW.value);
    const ny = clampAxis(cy - (cy - ty.value) * k, s, data.height, viewH.value);
    scale.value = animated ? withTiming(s, ANIM) : s;
    tx.value = animated ? withTiming(nx, ANIM) : nx;
    ty.value = animated ? withTiming(ny, ANIM) : ny;
  };

  const zoom = useDerivedValue(() => scale.value / fitScale.value);

  // --- Zoom à deux doigts --------------------------------------------------
  // Le point du dessin pincé reste sous les doigts. Garde-fous :
  //  - Android déclenche aussi le pinch à UN doigt (« zoom rapide » : double-tap puis
  //    glisser, fréquent quand on tape deux cases d'affilée) → ignoré.
  //  - Quand le nombre de doigts change, le point focal saute → nouvel ancrage.
  //  - Facteur d'échelle nul, négatif ou NaN → ignoré.
  const pinching = useSharedValue(false);
  const start = useSharedValue({ s: 1, tx: 0, ty: 0, fx: 0, fy: 0, base: 1 });
  const anchored = useSharedValue(false);

  const pinch = usePinchGesture({
    onActivate: () => {
      'worklet';
      anchored.value = false;
    },
    onUpdate: (e) => {
      'worklet';
      const valid = e.numberOfPointers === 2 && Number.isFinite(e.scale) && e.scale > 0;
      if (!valid) {
        anchored.value = false;
        pinching.value = false;
        return;
      }
      if (!anchored.value) {
        start.value = { s: scale.value, tx: tx.value, ty: ty.value, fx: e.focalX, fy: e.focalY, base: e.scale };
        anchored.value = true;
        pinching.value = true;
        showZoomUi();
        return;
      }
      const st = start.value;
      const s = Math.min(Math.max(st.s * (e.scale / st.base), fitScale.value * MIN_ZOOM), fitScale.value * MAX_ZOOM);
      const k = s / st.s;
      tx.value = clampAxis(e.focalX - (st.fx - st.tx) * k, s, data.width, viewW.value);
      ty.value = clampAxis(e.focalY - (st.fy - st.ty) * k, s, data.height, viewH.value);
      scale.value = s;
    },
    onFinalize: () => {
      'worklet';
      if (pinching.value) hideZoomUiLater();
      pinching.value = false;
      anchored.value = false;
    },
  });

  // --- Un doigt qui glisse : déplacer ------------------------------------------
  const pan = usePanGesture({
    minDistance: 8,
    maxPointers: 1,
    onUpdate: (e) => {
      'worklet';
      if (pinching.value || e.numberOfPointers > 1) return;
      touched.value = true;
      tx.value = clampAxis(tx.value + e.changeX, scale.value, data.width, viewW.value);
      ty.value = clampAxis(ty.value + e.changeY, scale.value, data.height, viewH.value);
    },
  });

  // --- Tap : remplir --------------------------------------------------------
  const animate = (index: number, x: number, y: number, color: string) => {
    const b = paths[index].getBounds();
    const s = scale.value;
    const { segments, total, width } = feltStrokes(b, x, y, s);
    // 0,5 s pour une case normale ; une grande case (à l'écran) prend plus de temps
    const area = b.width * b.height * s * s; // pt² à l'écran
    let ms = Math.round(Math.min(1400, 500 + Math.max(0, Math.sqrt(area) - 90) * 3));
    // taps rapprochés : l'animation raccourcit (0,5 s → 0,35 s) pour suivre le rythme de la main
    const now = Date.now();
    if (now - lastTap.current < QUICK_TAP_MS) ms = Math.max(350, Math.round(ms * 0.7));
    lastTap.current = now;
    const list = [...animsRef.current, { key: now * 1000 + index, index, color, ms, segments, total, width }];
    // pas de file d'attente : tout s'anime en parallèle, et les plus anciennes finissent d'un coup
    const dropped = list.slice(0, Math.max(0, list.length - MAX_ANIMS));
    animsRef.current = list.slice(-MAX_ANIMS);
    setAnims(animsRef.current);
    dropped.forEach((a) => onFillDoneRef.current?.(data.regions[a.index]));
    feelFill(ms, segments.length, Math.sqrt(area));
  };

  const tap = useTapGesture({
    runOnJS: true,
    maxDistance: 10,
    onActivate: (e) => {
      const x = (e.x - tx.value) / scale.value;
      const y = (e.y - ty.value) / scale.value;
      const region = hitTest(data.regions, paths, x, y);
      if (!region || coloring[region.id]) return;
      if (onTapRegion(region)) {
        const index = data.regions.indexOf(region);
        animate(index, x, y, data.palette[region.color]);
      }
    },
  });

  const gesture = useSimultaneousGestures(pinch, pan, tap);

  const transform = useDerivedValue(() => [{ translateX: tx.value }, { translateY: ty.value }, { scale: scale.value }]);

  return (
    <View style={styles.container} onLayout={onLayout}>
      <GestureDetector gesture={gesture}>
        <Canvas style={StyleSheet.absoluteFill}>
          {/* caché tant que pas cadré (opacité côté Skia : celle de la vue native ne se rafraîchit pas sur Android) */}
          <Group transform={transform} opacity={ready ? 1 : 0}>
            <Picture picture={fillPicture} />
            {anims.map((a) => (
              <FillAnimation key={a.key} anim={a} clip={paths[a.index]} onDone={endAnim} />
            ))}
            {/* grain du papier, par-dessus le blanc comme les couleurs */}
            <Rect x={0} y={0} width={data.width} height={data.height} blendMode="multiply" opacity={0.55}>
              <FractalNoise freqX={0.8} freqY={0.8} octaves={3} />
              <ColorMatrix
                matrix={[0.08, 0.08, 0.08, 0, 0.84, 0.08, 0.08, 0.08, 0, 0.84, 0.08, 0.08, 0.08, 0, 0.84, 0, 0, 0, 0, 1]}
              />
            </Rect>
            <Picture picture={highlightPicture} />
            <Picture picture={linePicture} />
            {numberLayers.map((l) => (
              <NumberLayer key={l.size} picture={l.picture} size={l.size} scale={scale} />
            ))}
          </Group>
        </Canvas>
      </GestureDetector>

      <Animated.View style={[styles.zoom, zoomUiStyle]} pointerEvents={zoomUiOn ? 'box-none' : 'none'}>
        <ZoomControl
          zoom={zoom}
          min={MIN_ZOOM}
          max={MAX_ZOOM}
          zoomTo={zoomTo}
          onRecenter={recenter}
          onActive={showZoomUi}
          onIdle={hideZoomUiLater}
        />
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.paper, overflow: 'hidden' },
  zoom: { position: 'absolute', right: 10, top: 0, bottom: 0, justifyContent: 'center' },
});
