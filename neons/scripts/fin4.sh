#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N; export OMP_NUM_THREADS=2 NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; rm -f prep.ok; ./prep.sh N4,N8,N10
(cd etape2; taskset -c 0,1 $W/corr/v/bin/python -B -W ignore toits.py $N/don N4,N8,N10 > $N/toits_4.txt 2>&1)
./img.sh im N10_face=36.6,8.5,-5.3/36.6,11.5,5.5/92 N10_rue=38.8,2.2,-3.4/36.3,5.4,5.5/62 N8_face=25.1,9,-5.3/25.1,11.5,5.5/80 N4_rue=34.5,3.5,3/36.1,7.4,-5.5/55 > img.out 2>&1
touch fin4.ok
