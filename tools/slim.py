"""Re-encode the heaviest picture bundles as smaller WebP. python tools/slim.py  (run from the site folder)"""
import re,io,base64,glob,os,numpy as np
from PIL import Image
def psnr(a,b):
    d=np.asarray(a.convert('RGB')).astype('f4')-np.asarray(b.convert('RGB')).astype('f4');return 99 if not d.any() else 10*np.log10(65025/(d**2).mean())
def rec(src,q,worst):
    def f(m):
        raw=base64.b64decode(m.group(2));
        if len(raw)<16000:return m.group(0)
        i=Image.open(io.BytesIO(raw));al=i.mode in('RGBA','LA','P');i=i.convert('RGBA' if al else 'RGB');b=io.BytesIO()
        if m.group(1)=='png':i.save(b,'WEBP',lossless=True,method=6,exact=True)
        else:i.save(b,'WEBP',quality=q,method=6,alpha_quality=90)
        if b.tell()>len(raw)*.93:return m.group(0)
        worst.append(psnr(i,Image.open(io.BytesIO(b.getvalue()))));return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    return re.sub(r'data:image/(\w+);base64,([A-Za-z0-9+/=]+)',f,src)
if __name__=='__main__':
    T=0
    for p in ['js/data.js']+sorted(glob.glob('photos/*.js'),key=os.path.getsize,reverse=True):
        n=os.path.getsize(p)
        if n<550000:continue
        w=[];s=open(p,encoding='utf-8').read();o=rec(s,82 if 'data' in p else 72,w)
        if len(o)<len(s)*.95:open(p,'w',encoding='utf-8').write(o);T+=n-len(o)
        print(p,n//1024,'->',min(len(o),len(s))//1024,'KB','worst PSNR',round(float(min(w)),1) if w else '-')
    print('saved',T//1024,'KB')
