from scenes import *
# usage: go.py W H spp outdir scene:v ...
W,H,sp=map(int,sys.argv[1:4]);O=sys.argv[4]+'/';os.makedirs(O,exist_ok=True)
for a in sys.argv[5:]:
    n,v=a.split(':');fn=O+f'{n}_{v}'
    if os.path.exists(fn+'_m.png'):continue
    try:
        t=time.time();s=S[n](float(v),W=W,H=H,spp=sp);b=time.time()-t;s.render(fn,mist=MI.get(n,(22,120)),hz=(222,196,160) if n=='dunes' else (190,208,224),hazemax=.6);print('  build',round(b,1),flush=True)
    except Exception as e:
        import traceback;print('FAIL',a,traceback.format_exc()[-260:],flush=True)
