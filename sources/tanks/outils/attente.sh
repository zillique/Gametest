#!/bin/bash
# Attend une carte libre, calcule la lumière de N1, referme SA carte (tanks) dans tous les cas.
O=/home/user/methode-projets/outils/colab.sh; cd "$(dirname "$0")"
for i in $(seq 1 16); do
 for g in "L4" "T4 --high-mem"; do
  s=$(timeout 420 bash $O new -s tanks --gpu $g </dev/null 2>&1)
  echo "$g : $(echo "$s" | tail -1 | cut -c1-160)"
  if timeout 60 bash $O sessions </dev/null 2>&1 | grep -q "tanks"; then
   echo "carte $g ouverte $(date +%T)"; trap 'timeout 90 bash $O stop -s tanks </dev/null; timeout 60 bash $O usage </dev/null' EXIT
   timeout 60 bash $O usage </dev/null
   echo 'import os; os.makedirs("/content/t",exist_ok=True)' > prep.py; timeout 90 bash $O exec -s tanks -f prep.py --timeout 60 </dev/null
   for f in lumiere.py scene.npz ciel_lumiere.hdr; do timeout 300 bash $O upload -s tanks $f /content/t/$f </dev/null | tail -1; done
   timeout 1800 bash $O exec -s tanks -f essai.py --timeout 1700 </dev/null
   timeout 200 bash $O download -s tanks /content/t/lum_N1.npz lum_N1_carte.npz </dev/null | tail -1
   exit 0
  fi
 done
 echo "essai $i refusé $(date +%T)"; sleep 360
done
echo "aucune carte libre en 1 h 40"
