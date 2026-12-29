#!/bin/bash
# Toute la fabrication, dans l'ordre. bash tout.sh <dossier de travail> <dossier des matieres ambientCG> [forme|peinture|export]
# <dossier> contient venv/ (bpy, pillow, scipy) et npm/ (three, @gltf-transform/*, meshoptimizer, sharp, ktx2-encoder).
set -e; cd "$(dirname "$0")"; D=$1; M=$2; E=${3:-forme}; P="$D/venv/bin/python -W ignore"; mkdir -p "$D/images" "$D/livre"
if [ "$E" = forme ]; then $P tank.py "$D"; $P controle.py "$D"; $P pose_tourelle.py "$D"; $P cuit.py "$D" 2048; $P detail.py "$D" "$M"; $P feu.py "$D"; fi
if [ "$E" != export ]; then for a in A B C; do $P peindre.py "$D" "$M" $a; done; fi
$P exporte.py "$D"; cp "$D/cartes/infos.json" "$D/livre/"; node compresse.mjs "$D" | grep -E "ko$|Mo$|rror"
