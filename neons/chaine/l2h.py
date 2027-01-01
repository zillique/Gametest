import subprocess
print(subprocess.run(r"""nvidia-smi --query-gpu=name --format=csv,noheader; mkdir -p /content/t; cd /content; mv installe.sh tout.py t/; cat part_* > t/paquet.tgz && rm part_*; cat lumR_* > t/lumR.tgz && rm lumR_*; sha256sum t/*.tgz; ls t""",shell=True,capture_output=True,text=True).stdout)
subprocess.Popen("cd /content/t && bash installe.sh > i.log 2>&1; echo FIN >> i.log",shell=True,start_new_session=True)
