from lib import *
L=[('oak','Oak Medium',11,.55),('ash','Ash Medium',21,.55),('pine','Pine Medium',3,.6),('pine2','Pine Large',9,.4),('aspen','Aspen Medium',8,.6)]
async def f(g):
    for n,p,s,k in L:
        d=await g.evaluate('''async([p,s,k])=>{const t=mkTree(p,s,{f:o=>{o.leaves.count=Math.max(1,Math.round(o.leaves.count*k));o.leaves.size*=1/Math.sqrt(k);try{for(const q in o.branch.segments)o.branch.segments[q]=Math.max(3,Math.round(o.branch.segments[q]*.6));for(const q in o.branch.sections)o.branch.sections[q]=Math.max(3,Math.round(o.branch.sections[q]*.6))}catch(e){}}});t.updateMatrixWorld(true);await new Promise(r=>setTimeout(r,1200));const o=[],b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)};t.traverse(m=>{if(!m.isMesh)return;const G=m.geometry,q=m.material,im=q.map&&q.map.image;let u=null;if(im){const c=document.createElement('canvas');c.width=im.width;c.height=im.height;c.getContext('2d').drawImage(im,0,0);u=c.toDataURL('image/png')}o.push({leaf:!!q.alphaTest,col:q.color.toArray(),flip:q.map?q.map.flipY:1,p:b64(new Float32Array(G.attributes.position.array)),uv:b64(new Float32Array(G.attributes.uv.array)),i:b64(new Uint32Array(G.index.array)),img:u})});return o}''',[p,s,k])
        import json,pickle,numpy as np
        o=[]
        for m in d:
            q=dict(leaf=m['leaf'],col=m['col'],flip=m['flip']);
            for a,t in(('p','f4'),('uv','f4'),('i','u4')):q[a]=np.frombuffer(base64.b64decode(m[a]),t)
            if m['img']:
                fn=f"/home/claude/hd/{n}_{'leaf' if m['leaf'] else 'bark'}.png";img(m['img']).save(fn);q['img']=fn;q['sz']=img(m['img']).size
            o.append(q);print(n,q['leaf'],len(q['p'])//3,len(q['i'])//3,q.get('sz'),q['col'],q['flip'])
        pickle.dump(o,open(f'/home/claude/hd/{n}.pkl','wb'))
asyncio.run(run(f))
