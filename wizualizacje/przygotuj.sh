#!/bin/bash
# Przygotowanie środowiska od zera (Linux): bash wizualizacje/przygotuj.sh
# Tworzy /home/claude/r3d z teksturami, modelami i samochodem oraz program /tmp/swiatlo.
set -e
R=$(cd "$(dirname "$0")/.." && pwd); D=/home/claude/r3d; mkdir -p $D/{tex,mod,out,wn,glb,final,wnetrza}
pip install --break-system-packages -q bpy scikit-image scipy pillow playwright
cd "$R" && [ -d node_modules ] || npm ci
for a in Concrete034 Fabric030 Fabric061 Carpet013 Marble012 Plaster001 Leather026 Grass004 Wood049 WoodFloor051 WoodFloor043 Gravel022 Ground037 PavingStones128; do
  [ -f $D/tex/$a/${a}_1K-JPG_Color.jpg ] && continue
  curl -sL -m 120 -o /tmp/$a.zip "https://ambientcg.com/get?file=${a}_1K-JPG.zip"; mkdir -p $D/tex/$a; unzip -qo /tmp/$a.zip -d $D/tex/$a; rm /tmp/$a.zip
done
(cd $D && python3 "$R/wizualizacje/get.py"); python3 "$R/wizualizacje/get_wn.py" $D
cp "$R"/wizualizacje/{scena,houses_data,elewacje,glb}.py $D/
[ -f $D/mod/auto.blend ] || python3 "$R/wizualizacje/auto.py" podglad /tmp
gcc -O3 -march=native -ffast-math -fopenmp "$R/tools/spacer/swiatlo.c" -o /tmp/swiatlo -lm
echo "GOTOWE: $D"
