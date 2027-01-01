"""Run by the publish workflow, on the copy that goes live. Gives scripts a new address on each
publish, so browsers never mix old and new files, and lists the files the phone app can save.
Use: python3 tools/publish.py VERSION PHOTOS_VERSION"""
import json,os,re,sys
V,P=sys.argv[1:3]
def sub(f,a,b,want=1):
    s=open(f,encoding='utf-8').read();s,n=re.subn(a,b,s)
    if n<want:sys.exit(f'{f}: nothing matched {a}')
    open(f,'w',encoding='utf-8').write(s)
for f in('index.html','lab.html'):sub(f,r'(src="(?:js|vendor)/[a-z0-9.-]+\.js)"',rf'\1?v={V}"',4)
sub('js/photo.js',r'photos/\$\{[^}]+\}\.js',lambda m:m[0]+'?v='+P,3)
sub('js/shell.js',r"src='lab\.html'",f"src='lab.html?v={V}'")
sub('sw.js','__VERSION__',V)
size=lambda f:os.path.getsize(f.split('?')[0])
def files(d):return sorted(os.path.join(r,x).replace('\\','/') for r,_,fs in os.walk(d) for x in fs)
used=set(re.findall(r'src="((?:js|vendor)/[^"]+)"',open('index.html').read()+open('lab.html').read()))
# Saved on a first visit: only what the page loads by itself, to spare people's data.
start=['index.html','lab.html','manifest.webmanifest','icons/icon-192.png','icons/favicon.png','vendor/leaflet.js','vendor/leaflet.css','art/world.webp','art/mercator.webp']+sorted(used)+files('art/base')
# Saved when the visitor asks for everything.
rest=[f for f in files('art')+files('icons') if f not in start]+[f'{f}?v={P}' for f in files('photos') if f.endswith('.js')]
json.dump({'v':V,'start':[[f,size(f)] for f in start],'rest':[[f,size(f)] for f in rest]},open('offline.json','w'))
print('start',len(start),sum(map(size,start))//1024,'KB; rest',len(rest),sum(map(size,rest))//1024,'KB')
