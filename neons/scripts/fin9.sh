#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11
$PY scene.py $D N1,$L > $N/fab.log 2>&1 || exit 1; rm -f $D/lum_N9*; $PY lumiere.py $D 6 lots=N9 proc=2 > $N/lum9.txt 2>&1 || exit 1; rm -f $D/s2.npz
$PY habille.py $D sol_sud sol_est N1 ${L//,/ } > $N/hab.log 2>&1 || exit 1; rm -f $D/scene.npz
export TROIS=$W/gr/node_modules/three; taskset -c 0,1 node compresse.mjs $D $W/carte/lot1b/paquet/npm > $N/comp.log 2>&1 || exit 1; rm -f $D/*.rgba; cp -n /home/user/gametest/sources/tanks/etape2/livre/ciel* $D/livre/
echo fini2 > $N/f5.txt
(TROIS=$W/tank3d/npm/node_modules/three taskset -c 0,1 node formes.mjs ../don N9; for n in N9; do $PY formes.py ../don $n; done) > $N/formes4.txt 2>&1
taskset -c 0,1 node tour.cjs $D N9 > $N/tour4.txt 2>&1; echo fin >> $N/tour4.txt
