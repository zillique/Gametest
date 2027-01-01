#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don; cd $N/etape2; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11
rm -f $D/s2.npz; $PY scene.py $D N1,$L > $N/fab.log 2>&1 || exit 1; ln $D/scene.npz $D/s2.npz
$PY - > $N/compte.txt <<'P'
import numpy as np
D='/tmp/claude-0/s/368334289549/scratchpad/neons/don/'; S=np.load(D+'scene.npz',allow_pickle=True)
for n in [f'N{i}' for i in range(1,12)]+['sol_est']:
    z=np.load(D+f'lum_{n}.npz',allow_pickle=True); k=[a for a in z.files]; print(n, len(S[n+'_P']), {a:z[a].shape for a in k if z[a].ndim})
P
$PY habille.py $D sol_sud sol_est N1 ${L//,/ } > $N/hab.log 2>&1 || exit 1
c() { taskset -c 0,1 node compresse.mjs $D $W/carte/lot1b/paquet/npm > $N/comp.log 2>&1 || exit 1; }
TROIS=$W/gr/node_modules/three; export TROIS; c; cp -n /home/user/gametest/sources/tanks/etape2/livre/ciel* $D/livre/
taskset -c 0,1 node prises.cjs $D $D/img 960 540 cuire > $N/cuire.txt 2>&1; c; rm -f $D/scene.npz $D/*.rgba; cp -n /home/user/gametest/sources/tanks/etape2/livre/ciel* $D/livre/
echo fini > $N/f3.txt; taskset -c 0,1 node tour.cjs $D N5,N11,N9 > $N/tour2.txt 2>&1
