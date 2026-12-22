# kompresuje modele z Blendera (katalog glb/) do public/3d
G=${1:-/home/claude/r3d/glb}
for f in $G/*.glb; do npx gltf-transform optimize $f public/3d/$(basename $f) --compress meshopt --texture-compress false --simplify false --palette false --join false --flatten false --prune-attributes false >/dev/null || exit 1; done; cp $G/*.json public/3d/
