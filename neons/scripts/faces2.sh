#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N
rm -rf ctx_avec; mv don/contexte ctx_avec; ln -s $N/ctx_sans don/contexte; ./nrun.sh faces_neons.cjs face; rm don/contexte; mv ctx_avec don/contexte; $W/corr/v/bin/python planches.py
