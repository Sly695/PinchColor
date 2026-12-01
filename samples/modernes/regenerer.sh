#!/bin/bash
# Régénère tout le catalogue de l'app (niveau = rayon médian pondéré par l'aire).
cd "$(dirname "$0")/../.."
A=app/src/data/artworks; I=app/assets/artworks
for a in sekigahara:source-hd.jpg suhara:source-hd.jpg kutsukake:source.jpg musa:source.jpg seba:source.jpg tsumagome:source.jpg ochiai:source.jpg; do
  n=${a%%:*}; f=${a##*:}; rm -rf samples/cc0-$n/out
  echo -n "$n : "; python -X utf8 -W ignore -m pipeline samples/cc0-$n/$f samples/cc0-$n/out | head -1
  cp samples/cc0-$n/out/regions.json $A/$n.json; cp samples/cc0-$n/out/lines.png $I/$n-lines.png
done
rm -rf samples/abstract && python -X utf8 -W ignore scripts/make_abstract.py
for m in vitrail mandala vagues arabesques; do cp samples/abstract/$m/regions.json $A/$m.json; cp samples/abstract/$m/lines.png $I/$m-lines.png; done
python -I -X utf8 -c "
import json,subprocess,sys
from PIL import Image
for s in json.load(open('samples/modernes/selection.json',encoding='utf-8')):
    out='samples/modernes/final/'+s['id']
    r=subprocess.run([sys.executable,'-X','utf8','-W','ignore','-m','pipeline','samples/modernes/'+s['file'],out,'--max-cells','70'],capture_output=True,text=True)
    print(s['id'],':',r.stdout.strip().splitlines()[0] if r.stdout else r.stderr[-300:])
    import shutil
    shutil.copy(out+'/regions.json','app/src/data/artworks/'+s['id']+'.json'); shutil.copy(out+'/lines.png','app/assets/artworks/'+s['id']+'-lines.png')
    im=Image.open('samples/modernes/'+s['file']).convert('RGB'); im.thumbnail((900,1400), Image.LANCZOS); im.save('app/assets/artworks/'+s['id']+'-original.jpg', quality=82, optimize=True, progressive=True)
"
echo fini
