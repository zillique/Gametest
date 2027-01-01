#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; while [ ! -s $N/r6i.txt ] || ! grep -q "^fin" $N/r6i.txt; do sleep 3; done; cd $N/etape2; taskset -c 0,1 $W/corr/v/bin/python -B -W ignore toits.py /dev/shm/neons_t N6,N7,N8,N9,N10 > $N/toits3.txt 2>&1
