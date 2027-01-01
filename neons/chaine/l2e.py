import subprocess
print(subprocess.run(r"""cd /content/t; set -e
mkdir -p p1; cp -r paquet/sortie/livre paquet/sortie/apres paquet/sortie/avant paquet/sortie/images paquet/sortie/telephone paquet/sortie/*.txt paquet/sortie/lots.json paquet/sortie/film_rue_ouest.mp4 p1/; cp paquet/sortie/reduit_*.npz paquet/sortie/choix_*.npz p1/; cp tout.log p1/
cp paquet/etape2/limites.py p1/limites.avant.py
sed -i "s/^SERRE = \(.*'V7': .6}\)/SERRE = \1 | {f'R{i}': .8 for i in range(2, 7)}/" paquet/etape2/limites.py; grep -n ^SERRE paquet/etape2/limites.py | cut -c1-140; cd paquet/etape2; python3 -c "import limites; print(limites.SERRE)"; cd ../..
tar czf lumR.tgz -C paquet/sortie $(cd paquet/sortie; ls lum_R[2-6].npz lum_sol_ouest.npz lum_debris_*.npz lum.json) ; split -b 15728640 -d lumR.tgz lumR_
cd p1; mkdir -p v; for f in apres/R*_6m.* avant/R*_6m.* images/* telephone/R*face*; do ffmpeg -loglevel error -y -i $f -q:v 3 v/$(echo $f | tr / _ | sed 's/png$/jpg/'); done; tar cf ../vues1.tar v film_rue_ouest.mp4 *.txt lots.json; cd ..; split -b 15728640 -d vues1.tar vues1_; ls -la lumR_* vues1_*; sha256sum lumR.tgz vues1.tar""",shell=True,capture_output=True,text=True))
subprocess.Popen("cd /content/t && CARTE=egl python tout.py 1600 reduit,scene_reduite,pages,livre3,apres,ecart,images,telephone,controle > tout2.log 2>&1; echo FIN $? >> tout2.log",shell=True,start_new_session=True);print('lance')
