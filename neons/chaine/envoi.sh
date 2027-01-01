cd /tmp/claude-0/s/368334289549/scratchpad/carte/lot1b; O=/home/user/methode-projets/outils/colab.sh
bash $O new -s rue --gpu T4 </dev/null
echo 'import os; os.makedirs("/content/t",exist_ok=True); print("DOSSIER")' > d.py; bash $O exec -s rue -f d.py --timeout 40 </dev/null
ls tout.py installe.sh part_* | xargs -P 4 -I{} sh -c 'for k in 1 2 3 4; do timeout 200 bash '$O' upload -s rue {} /content/t/{} </dev/null >/dev/null 2>&1 && exit 0; sleep 5; done; echo ECHEC {}'
cat > g.py <<'P'
import subprocess as s
print(s.run("cd /content/t; cat part_* > paquet.tgz; rm part_*; sha256sum paquet.tgz | cut -c1-16; nproc",shell=True,capture_output=True,text=True).stdout)
s.Popen("cd /content/t; (bash installe.sh > ins.log 2>&1; tail -1 ins.log | grep -q pret && CARTE=egl python3 tout.py 1600 > tout.log 2>&1; echo ARRET >> ins.log)",shell=True,start_new_session=True); print("PARTI")
P
bash $O exec -s rue -f g.py --timeout 100 </dev/null; echo ENVOYE
