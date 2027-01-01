#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=/dev/shm/neons_t; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; while pgrep -f t4.sh >/dev/null; do sleep 2; done
for n in N2 N3 N4 N5 N6 N7 N8 N9 N10 N11; do TROIS=$W/tank3d/npm/node_modules/three taskset -c 0,1 node formes.mjs $D $n >/dev/null; $PY formes.py $D $n; done > $N/formes2.txt 2>&1
$PY faces.py $D N2,N3,N5,N6,N7,N8,N9,N10,N11 > $N/faces.txt 2>&1
$N/r6img.sh > $N/r6i.txt 2>&1; echo fin >> $N/r6i.txt
