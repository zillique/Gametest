import subprocess
print(subprocess.run(r"""cd /content/t; C=paquet/sortie/controle.txt; grep -E "^R[1-6] lumiere|^pages|^poids|fautes \[" $C | cut -c1-330; cat paquet/sortie/reduit.txt | cut -c1-70; grep -E "^(R|sol|deb)" paquet/sortie/ecart.txt; du -sm paquet/sortie/livre p1/livre; python3 - <<'P'
import json
for p in('p1/lots.json','paquet/sortie/lots.json'):
    L=json.load(open('/content/t/'+p))['lots']; d={}
    for k,v in L.items(): d.setdefault(v['page'],[]).append(k)
    print(p,d)
P
cat paquet/etape2/ecart.py | head -40""",shell=True,capture_output=True,text=True).stdout)
