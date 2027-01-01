#!/bin/bash
# bash lance.sh nom niveau graine0 nombre [REGLAGE=valeur ...]   2 processus au plus, lots de 2 parties ; resultat res/nom-niveau.jsonl
cd "$(dirname "$0")"; n=$1; l=$2; g=$3; k=$4; shift 4; t=$(mktemp -d)
for ((i=0;i<k;i+=2)); do echo $((g+i)); done | xargs -P 2 -I{} env "$@" sh -c "node mesure2.mjs $l {} 2 > $t/{}.j"
cat $t/*.j > res/$n-$l.jsonl; node bilan.mjs res/$n-$l.jsonl
