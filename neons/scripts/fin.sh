#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11
$PY scene.py $D N1,$L > $N/fab.log 2>&1 || exit 1; rm -f $D/lum_N11*; $PY lumiere.py $D 6 lots=N11 proc=2 > $N/lum11.txt 2>&1 || exit 1; rm -f $D/s2.npz
$PY habille.py $D sol_sud sol_est N1 ${L//,/ } > $N/hab.log 2>&1 || exit 1; rm -f $D/scene.npz
export TROIS=$W/gr/node_modules/three; taskset -c 0,1 node compresse.mjs $D $W/carte/lot1b/paquet/npm > $N/comp.log 2>&1 || exit 1; rm -f $D/*.rgba; cp -n /home/user/gametest/sources/tanks/etape2/livre/ciel* $D/livre/
echo fini2 > $N/f4.txt
(TROIS=$W/tank3d/npm/node_modules/three taskset -c 0,1 node formes.mjs ../don N4,N5,N6,N9,N11,sol_est; for n in N4 N5 N6 N9 N11; do $PY formes.py ../don $n; done) > $N/formes3.txt 2>&1
taskset -c 0,1 node tour.cjs $D N11 > $N/tour3.txt 2>&1; echo fin >> $N/tour3.txt
