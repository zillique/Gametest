#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don6; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2
$PY scene.py $D R1,R6 > $N/r6s.log 2>&1 || { tail -5 $N/r6s.log | cut -c1-600; exit 1; }; grep "^R6" $N/r6s.log | cut -c1-60
export TROIS=$W/tank3d/npm/node_modules/three; node formes.mjs $D R6 >/dev/null; $PY formes.py $D R6 image 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g'
