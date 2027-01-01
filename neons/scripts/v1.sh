#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"
./ess.sh N4,N7,N8,N9,N10 80 200 > ess.out 2>&1; cd etape2; $PY appuis.py $N/don N4,N7,N8,N9,N10 > $N/ap.out 2>&1; cd ..
if [ "$1" = ctx ]; then sed '/^mkdir/d' ctx.sh > ctxb.sh; chmod +x ctxb.sh; ./ctxb.sh > ctxb.out 2>&1
T=/dev/shm/neons_s; mkdir -p $T/formes; ln -sfn $N/ctx_sans $T/contexte; ln -sfn $N/don/mat $T/mat; cp $N/don/ciel_*.hdr $T/; (cd etape2; $PY scene.py $T N7 > $N/sans.log 2>&1); rm -rf $T; fi
echo ok > v1.ok
