import subprocess
print(subprocess.run(r"""cd /content/t; grep -nE " code [0-9]" tout.log; nproc; free -g | sed -n 2p; cat paquet/etape2/limites.py | head -40; cat tout.py; ls paquet/etape2; ls -la paquet/don | cut -c20-120 | head -60; ls paquet/sortie; python3 -c "
import json;d=json.load(open('paquet/sortie/lots.json'));print({k:(v if not isinstance(v,(list,dict)) else type(v).__name__) for k,v in d.items()} if isinstance(d,dict) else len(d)); print(str(d)[:600])" """,shell=True,capture_output=True,text=True).stdout)
