import subprocess
if open('/content/t/i.log').read().rstrip().endswith('FIN'):
    subprocess.Popen("cd /content/t && CARTE=egl python tout.py 1600 > tout.log 2>&1; echo FIN $? >> tout.log",shell=True,start_new_session=True);print('lance')
else: print('pas pret')
