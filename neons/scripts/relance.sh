#!/bin/bash
cd /tmp/claude-0/s/368334289549/scratchpad/neons; export NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules; L=N2,N3,N4,N5,N6,N7,N8,N9,N10,N11
./fab.sh $L ${1:-N1,$L} 6 && echo ok > relance.ok
