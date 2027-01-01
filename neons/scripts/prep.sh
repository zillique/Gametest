#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N
L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11; ./fab.sh $L ${1} > prep.out 2>&1 || exit 1
cd etape2; TROIS=$W/gr/node_modules/three NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules taskset -c 0,1 node tour.cjs $N/don $1 > $N/tour_2.txt 2>&1; cd ..; echo ok > prep.ok
