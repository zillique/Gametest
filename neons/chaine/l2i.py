import subprocess
subprocess.Popen("cd /content/t && cat part_* > paquet.tgz && sha256sum paquet.tgz > i.log && rm part_* && bash installe.sh >> i.log 2>&1; echo FIN >> i.log",shell=True,start_new_session=True);print('ok')
