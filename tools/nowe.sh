# kopiuje gotowe rendery do obrazy/ (brakujące zastępuje podglądem)
for h in sg1 abakon flix vizja; do for v in A_lot A_ogrod A_ulica C_lot; do s=/home/claude/r3d/final/${h}_$v.png; [ -f $s ] || exit 1; if ! cmp -s $s obrazy/nowe_${h}_$v.png; then cp $s obrazy/nowe_${h}_$v.png; rm -f public/img/nowe_${h}_$v-*; fi; done; done
