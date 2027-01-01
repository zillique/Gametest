#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=/dev/shm/neons_t; mkdir -p $D/formes; ln -sfn $N/don/contexte $D/contexte; ln -sfn $N/don/mat $D/mat; cp -n $N/don/ciel_*.hdr $D/; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"
$PY scene.py $D $1 | grep "^N" | cut -c1-40; rm -f $D/scene.npz; $PY toits.py $D $1
