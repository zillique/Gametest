import subprocess;print(subprocess.run('tail -c 1800 /content/t/tout.log; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader',shell=True,capture_output=True,text=True).stdout)
