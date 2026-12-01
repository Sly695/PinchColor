import { Canvas, Group, Image, Path, useImage } from '@shopify/react-native-skia';
import type { RegionsFile } from '../data/types';
import type { Coloring } from '../lib/progress';
import { useRegionPaths } from '../lib/paths';

type Props = {
  data: RegionsFile;
  /** Trait de l'artiste (PNG transparent), `require(...)`. */
  lineart?: number;
  /** Les couleurs posées par l'utilisateur (cases absentes : blanches). */
  coloring?: Coloring;
  size: number;
  /** Affiche les couleurs d'origine de l'illustration (aperçu, version non commencée). */
  reference?: boolean;
};

/** Rendu statique (vignette du catalogue, écran de fin). */
export function ArtworkView({ data, lineart, coloring, size, reference }: Props) {
  const paths = useRegionPaths(data);
  const lineImage = useImage(lineart ?? null);
  const scale = size / Math.max(data.width, data.height);

  return (
    <Canvas style={{ width: data.width * scale, height: data.height * scale }}>
      <Group transform={[{ scale }]}>
        {data.regions.map((r, i) => {
          const color = reference ? data.palette[r.color] : (coloring?.[r.id] ?? '#FFFFFF');
          return (
            <Group key={r.id}>
              <Path path={paths[i]} color={color} />
              {/* déborde d'un pixel écran sous les voisines : pas de liseré clair entre deux cases */}
              <Path path={paths[i]} color={color} style="stroke" strokeWidth={1 / scale} />
            </Group>
          );
        })}
        {/* Sans trait d'artiste, on dessine les contours des cases */}
        {!lineart &&
          data.regions.map((r, i) => (
            <Path key={`s${r.id}`} path={paths[i]} style="stroke" strokeWidth={2.5} color="#BDB6A8" />
          ))}
        {lineImage && <Image image={lineImage} x={0} y={0} width={data.width} height={data.height} fit="fill" />}
      </Group>
    </Canvas>
  );
}
