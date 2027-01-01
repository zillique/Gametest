#!/bin/bash
# image de R6 depuis la rue, avec r6_avant.py puis r6.py : meme lumiere d'essai (6 passages)
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; D=$N/don6; E=$N/e6; mkdir -p $E; PY="taskset -c 0,1 $W/corr/v/bin/python -B -W ignore"; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules TROIS=$W/gr/node_modules/three
cp /home/user/gametest/sources/tanks/etape2/livre/reflet_* /home/user/gametest/sources/tanks/etape2/livre/ciel* $D/livre/
P() { taskset -c 0,1 node prises.cjs $D $N/im6_$1 1280 960 - face=-40,2.2,-2/-39.5,8,7/70 haut=-36,2.6,-1/-38.8,9.5,7/40 pres=-38,7,1/-37.3,9.8,7/50; }
cd $E; P avant; cd $N
for v in apres; do rm -rf $E; mkdir -p $E $N/maq6; cp -r $N/etape2/. $E/; [ $v = avant ] && cp $N/r6_avant.py $E/r6.py; cd $E; [ $v = avant ] || rm -f $D/lum_*
$PY scene.py $D R1,R6 || exit 1; [ -f $D/lum_R6.npz ] || $PY lumiere.py $D 6 lots=R6 proc=2 || exit 1; python3 $N/comble.py $D; $PY habille.py $D R6 || exit 1; rm -f $D/scene.npz; taskset -c 0,1 node compresse.mjs $D $W/carte/lot1b/paquet/npm || exit 1; cp /home/user/gametest/sources/tanks/etape2/livre/ciel* /home/user/gametest/sources/tanks/etape2/livre/reflet_* $D/livre/; rm -f $D/*.rgba
P $v; done; rm -rf $E
