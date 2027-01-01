#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"
./fab.sh $L || exit 1
./apres2.sh
cd etape2; (TROIS=$W/tank3d/npm/node_modules/three taskset -c 0,1 node formes.mjs $D $L; $PY formes.py $D $L) > $N/formes_fin.txt 2>&1
$PY appuis.py $D $L > $N/appuis_apres.txt 2>&1; $PY toits.py $D $L > $N/toits_fin.txt 2>&1
TROIS=$W/gr/node_modules/three taskset -c 0,1 node tour.cjs $D $L > $N/tour_fin.txt 2>&1; echo fin > $N/fin10.ok
