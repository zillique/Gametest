#!/bin/bash
export NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules TROIS=/tmp/claude-0/s/368334289549/scratchpad/gr/node_modules/three; cd /tmp/claude-0/s/368334289549/scratchpad/neons; taskset -c 0,1 node "$@"
