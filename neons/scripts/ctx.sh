#!/bin/bash
W=/tmp/claude-0/s/368334289549/scratchpad; N=$W/neons; cd $N/etape2; export NODE_PATH=/opt/node-tools/node_modules:/opt/node22/lib/node_modules TROIS=$W/gr/node_modules/three; L=V1,V2,V3,V4,V5,V6,V7,V8,N1,N2,N3,N4,N5,N6,N7,N8,N9,N10,N11,A1,R1,R2,R3,R4,R5,R6
mkdir -p $N/don/contexte; (cd /home/user/gametest/sources/tanks/etape2; taskset -c 0,1 node contexte.cjs $N/don/contexte $L > $N/ctx.log 2>&1)
# pour les planches seulement : sans les cables, le linge et les fanions tendus en travers de la rue, que le cadrage coupe
sed "s/filtre(p); r.fulfill/filtre(p); p.cables = []; p.linge = []; p.fanions = []; p.vehicules = p.vehicules.filter(v => v.type !== 'camionnette' || v.epave); r.fulfill/" contexte.cjs | sed "s#'../../..'#'.'#" > contexte_sans.cjs; grep -c "p.fanions = \[\]" contexte_sans.cjs
taskset -c 0,1 node contexte_sans.cjs $N/ctx_sans $L > $N/ctx2.log 2>&1; rm contexte_sans.cjs; echo fini > $N/ctx.ok
