# kopiuje gotowe rendery wariantów B, C i D do obrazy/ i usuwa stare miniatury
for f in /home/claude/r3d/final5/*.png; do n=$(basename $f .png); o=obrazy/nowe_$n.jpg; if [ ! -s $o ] || [ $f -nt $o ]; then convert $f -quality 93 $o; rm -f public/img/nowe_$n-*; fi; done
