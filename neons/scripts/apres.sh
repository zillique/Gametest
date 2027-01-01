#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N; while pgrep -f relance.sh >/dev/null; do sleep 3; done; [ -f relance.ok ] || exit 1
T=/dev/shm/neons_s; mkdir -p $T/formes; ln -sfn $N/ctx_sans $T/contexte; ln -sfn $N/don/mat $T/mat; cp -n $N/don/ciel_*.hdr $T/; (cd etape2; taskset -c 0,1 $W/corr/v/bin/python -B -W ignore scene.py $T N7 > $N/sans.log 2>&1); rm -rf $T; ls ctx_sans | grep -c _net
rm -rf ctx_avec; mv don/contexte ctx_avec; ln -s $N/ctx_sans don/contexte; ./nrun.sh faces_neons.cjs face; rm don/contexte; mv ctx_avec don/contexte
$W/corr/v/bin/python planches.py
./img.sh im N6_rue=22,2.2,-1.5/12,7,5.5/62 N6_bas=13.1,1.9,-2.8/13.1,2.6,5.5/70 N7_rue=28,2.2,-1.5/18,7,5.5/62 N7_bas=19,1.9,-2.8/19,2.6,5.5/70 N8_rue=34,2.2,-1.5/24,7,5.5/62 N9_rue=40,2.2,-1.5/30,7,5.5/62 N9_bas=31.1,1.9,-2.8/31.1,2.6,5.5/70 N5_haut=36,19,3/42,23,-6/50 N8_haut=31,13,-4/25,17.5,6/55 N11_rue=33,2.2,-1.5/43,7,5.5/62 N11_haut=36,9,-4/42.5,10,5.5/60 N6_haut=19,22,-9/13.5,20,6/60 N7_haut=19,17,-5/19,21,6/75 cables1=24.5,3,-4/14,8.5,2/75 cables2=27,3,0/34,8.5,-2/75 cables3=41,3,0/33,9,0/78
echo ok > apres.ok
