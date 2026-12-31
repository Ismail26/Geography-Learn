"""photos/bands.js and photos/unmix.js"""
import io,base64,json,numpy as np
from PIL import Image,ImageFilter
D='/home/claude/gx/'
def uri(i,**k):b=io.BytesIO();i.save(b,'WEBP',method=6,**k);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
bl=uri(Image.new('RGB',(16,10)),quality=60);L=lambda n:Image.open(f'fin/{n}.png').convert('RGB').filter(ImageFilter.UnsharpMask(1.1,50,2))
F=[];d=[]
for v in('0','0.25','0.5','0.75','1'):
    i=L('plot_'+v);F.append(uri(i,quality=76));a=np.asarray(i.resize((640,400))).astype('f4')[51:349,21:320];g=(a[...,1]>a[...,0]*1.02).mean();d.append([round(float(g),3)]+[int(q) for q in a.reshape(-1,3).mean(0)])
print(d)
for n,o in(('bands',dict(f=[uri(L('bench_0'),quality=86)],m=[bl])),('unmix',dict(f=F,m=[bl]*5,d=d))):s=f'PH.{n}='+json.dumps(o)+';';open(D+f'photos/{n}.js','w').write(s);print(n,len(s)//1024,'KB')
