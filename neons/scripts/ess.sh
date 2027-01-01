#!/bin/bash
# ess.sh N2[,N3] [lignes] : scene avec N1 et les immeubles demandes, puis formes
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N/etape2; PY="$W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2
taskset -c 0,1 $PY scene.py $N/don N1,$1 fin > $N/ess.log 2>&1 || { tail -5 $N/ess.log | cut -c1-700; exit 1; }
for n in ${1//,/ }; do grep "^$n" $N/ess.log | cut -c1-${3:-620}; done; export TROIS=$W/tank3d/npm/node_modules/three; node formes.mjs $N/don $1 >/dev/null; taskset -c 0,1 $PY formes.py $N/don $1 image 2>&1 | sed 's/np.float64(\([-0-9.]*\))/\1/g' > $N/formes.log; tail -${2:-30} $N/formes.log
