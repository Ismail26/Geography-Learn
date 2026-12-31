import sys
A=sys.argv[1:];sys.argv=['x','look'] if 0 else ['x']
from beasts import *
W,H,SP,OUT,stage,K=int(A[0]),int(A[1]),int(A[2]),A[3],int(A[4]),int(A[5]);fr=[int(q) for q in A[6].split(',')] if ',' in A[6] or A[6].isdigit() else list(range(*[int(q) for q in A[6].split('-')]));box=[float(q) for q in A[7].split(',')] if len(A)>7 else None
s=savanna(stage/3,W=W,H=H,spp=SP);s.sc.cycles.seed=3
if stage:herd(s,s.G,stage,Beast('gazelle',2),Beast('gazelle',0),Beast('leopard') if stage>2 else None,(lambda b:(setattr(b,'scale',.80),b)[1])(Beast('jackal',2)) if stage>1 else None)
if box:r=s.sc.render;r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=box[0],box[1],1-box[3],1-box[2]
import os
for i in fr:
    fn=f'{OUT}/sv{stage}_{i:02d}'
    if os.path.exists(fn+'_m.png'):continue
    if stage:tick(s,s.G,i,K)
    s.render(fn,**s.RK)
