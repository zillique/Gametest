#!/bin/bash
# img.sh sortie nom=x,y,z/x,y,z/champ ... : images de la scene en cours
N=/tmp/claude-0/s/368334289549/scratchpad/neons; cd $N/etape2; export NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules TROIS=/tmp/claude-0/s/368334289549/scratchpad/gr/node_modules/three
o=$1; shift; taskset -c 0,1 node prises.cjs $N/don $N/$o ${L:-1280} ${H:-960} - "$@" 2>&1 | tail -3
