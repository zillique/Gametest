#!/bin/bash
# fab.sh scene lots_a_eclairer [passes] : scene (N1 et la liste), lumiere d'essai des lots donnes, habille tout, compresse
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2; S=; [[ ,$1, == *,N2,* ]] && S=sol_est
$PY scene.py $D N1,$1 > $N/fab.log 2>&1 || { tail -5 $N/fab.log | cut -c1-700; exit 1; }
[ -n "$2" ] && { $PY lumiere.py $D ${3:-6} lots=$2 proc=2 > $N/lum.log 2>&1 || { tail -5 $N/lum.log; exit 1; }; }
$PY habille.py $D sol_sud $S N1 ${1//,/ } > $N/hab.log 2>&1 || { tail -5 $N/hab.log| cut -c1-700; exit 1; }
taskset -c 0,1 node compresse.mjs $D $W/carte/lot1b/paquet/npm > $N/comp.log 2>&1 || { tail -5 $N/comp.log; exit 1; }
cp -n /home/user/gametest/sources/tanks/etape2/livre/ciel* $D/livre/ 2>/dev/null; rm -f $D/scene.npz $D/*.rgba; echo fini
