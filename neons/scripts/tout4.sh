#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N; export OMP_NUM_THREADS=2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11
rm -f prep.ok; ./prep.sh N8; [ -f prep.ok ] || exit 1
./faces2.sh > faces2.out 2>&1
./img.sh im N10_rue=46,2.2,-1.5/35.6,7,5.5/62 N10_bas=38.8,2.2,-3.4/36.3,5.4,5.5/62 N10_face=36.6,8.5,-5.3/36.6,11.5,5.5/92 N8_rue=34,2.2,-1.5/24,7,5.5/62 N8_haut=31,13,-4/25,17.5,6/55 N8_bas=25.1,3.6,-3.2/25.1,5.2,5.5/72 N9_rue=40,2.2,-1.5/30,7,5.5/62 N9_bas=31.1,1.9,-2.8/31.1,2.6,5.5/70 N9_haut=36,22,-8/31,22,6/60 > img.out 2>&1
cd etape2; export NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules
(TROIS=$W/tank3d/npm/node_modules/three taskset -c 0,1 node formes.mjs $D $L; $PY formes.py $D $L) > $N/formes_fin.txt 2>&1; $PY appuis.py $D $L > $N/appuis_apres.txt 2>&1; echo code $? >> $N/appuis_apres.txt; $PY toits.py $D N8,N9,N10 > $N/toits_3.txt 2>&1; echo ok > $N/tout4.ok
