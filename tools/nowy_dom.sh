#!/bin/bash
# Wszystkie obrazy, modele i światło jednego domu: bash tools/nowy_dom.sh <id domu>   (ok. 20-25 min na 2 rdzeniach)
# Wcześniej: wpisy w danych (CLAUDE.md, "Nowy dom krok po kroku") i wizualizacje/przygotuj.sh. Uruchamiać w tle.
d=$1; R=$(cd "$(dirname "$0")/.." && pwd); D=/home/claude/r3d; cd "$R"; [ -n "$d" ] || { echo "podaj id domu"; exit 1; }
python3 tools/dane.py | grep "^$d " | grep -q " zgodna" || { echo "STOP: suma powierzchni niezgodna"; exit 1; }
node tools/spacer/ustaw.mjs | grep -q "uwag: 0" || { echo "STOP: ustaw.mjs ma uwagi"; exit 1; }
node tools/spacer/eksport.mjs $D/wn $d; cp wizualizacje/{scena,houses_data,elewacje,glb}.py $D/
rm -rf $D/glb_$d; mkdir -p $D/glb_$d; (cd $D; for v in A B D; do python3 scena.py $d $v glb 10 10 1 glb_$d >/tmp/nd.log 2>&1 || echo "BLAD glb $v"; done); bash tools/modele.sh $D/glb_$d
for q in "A lot" "A ulica" "A ogrod" "C lot"; do set -- $q; n=nowe_${d}_$1_$2; (cd $D; python3 scena.py $d $1 $2 1600 1067 12 out/$n.png >/tmp/nd.log 2>&1 || echo "BLAD $n"); rm -f public/img/$n-*; convert $D/out/$n.png -quality 92 obrazy/$n.jpg; done
H=$(python3 -c "import json;d=json.load(open('$D/wn/$d.json'));w=d['xs'][-1]-d['xs'][0];g=d['ys'][-1]-d['ys'][0];print(int(max(.62,min(1.2,(g*.98+1.9)/(w*1.04+.6)))*1600)//2*2)")
python3 wizualizacje/wnetrza.py $d gora 1600 $H 40 $D/out/rzut3d_$d.png >/tmp/nd.log 2>&1 || echo "BLAD rzut3d"; rm -f public/img/rzut3d_$d-*; convert $D/out/rzut3d_$d.png -quality 92 obrazy/rzut3d_$d.jpg
node tools/spacer/swiatlo.mjs 90 $d | cut -c1-90; node tools/obrazy.mjs; npm run build | tail -1
python3 tools/spacer/zdjecia.py $d; rm -f public/img/spacer_${d}_*; node tools/obrazy.mjs; npm run build | tail -1; echo "DOM $d GOTOWY"
