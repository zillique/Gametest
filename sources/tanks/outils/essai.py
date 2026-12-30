import subprocess,time,os,json
t=time.time()
def r(c,sec=1500):
    q=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=sec);print((q.stdout+q.stderr)[-2500:],flush=True);return q.returncode
r('nproc; free -g|head -2; nvidia-smi --query-gpu=name,memory.total --format=csv; python --version')
r('pip install -q bpy==5.3.1 2>&1|tail -3'); print('installation',round(time.time()-t),flush=True)
u=time.time(); r('cd /content/t && python lumiere.py . 400 GPU lots=N1'); print('N1',round(time.time()-u),'s',flush=True)
r('ls -la /content/t; nvidia-smi --query-gpu=memory.used --format=csv')
