"""photos/projection.js, photos/scatter.js, photos/minerals.js"""
import io,base64,json,numpy as np
from PIL import Image,ImageFilter
D='/home/claude/gx/'
def uri(i,**k):b=io.BytesIO();i.save(b,'WEBP',method=6,**k);return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
bl=uri(Image.new('RGB',(16,10)),quality=60);L=lambda n:Image.open(f'fin/{n}.png').convert('RGB').filter(ImageFilter.UnsharpMask(1.1,50,2))
def out(n,o):s=f'PH.{n}='+json.dumps(o)+';';open(D+f'photos/{n}.js','w').write(s);print(n,len(s)//1024,'KB')
E9=[str(i/16) if i%16 else str(i//16) for i in range(17)];out('projection',dict(f=[uri(L('peel_'+v),quality=72) for v in E9],m=[bl]*17))
F=[];M=[]
for v in('0','0.2','0.4','0.6','0.8','1'):
    F.append(uri(L('skies_'+v),quality=80));q=np.asarray(Image.open(f'fin/skies_{v}_m.png').convert('RGB')).copy();q[...,1:]=0;M.append(uri(Image.fromarray(q).resize((400,250)),quality=60))
sk=Image.fromarray(np.asarray(Image.open('fin/skies_1_m.png').convert('RGB'))[...,1]).resize((640,400),Image.LANCZOS);al=Image.new('RGBA',(640,400),(255,255,255,0));al.putalpha(sk);b=io.BytesIO();al.save(b,'WEBP',lossless=True,method=6);out('scatter',dict(f=F,m=M,s=['data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()]))
b=io.BytesIO();Image.open('fin/rocks_0_z.png').convert('RGB').resize((400,250),Image.LANCZOS).save(b,'WEBP',lossless=True,method=6);out('minerals',dict(f=[uri(L('rocks_0'),quality=84)],m=[bl],s=['data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()]))
