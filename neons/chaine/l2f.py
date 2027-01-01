import subprocess
print(subprocess.run("grep -E ' code [0-9]|^FIN|FINI' /content/t/tout2.log",shell=True,capture_output=True,text=True).stdout)
