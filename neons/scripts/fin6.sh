#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"
./apres2.sh; cd etape2
(TROIS=$W/tank3d/npm/node_modules/three taskset -c 0,1 node formes.mjs $D N6; $PY formes.py $D N6) > $N/formes_n6.txt 2>&1
$PY appuis.py $D N2,N3,N4,N5,N6,N7,N8,N9,N10,N11 > $N/appuis_apres.txt 2>&1; echo code $? >> $N/appuis_apres.txt; $PY toits.py $D N6 > $N/toits_n6.txt 2>&1; echo ok > $N/fin6.ok
