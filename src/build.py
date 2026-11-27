import re, json, os, shutil
from PIL import Image, ImageDraw
src=open('app.html',encoding='utf-8').read()
body=re.sub(r'<title>.*?</title>\s*<meta name="claude:viewport-fit-sides"[^>]*>\s*','',src,flags=re.S)
os.makedirs('dist',exist_ok=True)
shutil.copytree('/home/claude/fedb/img','dist/img',dirs_exist_ok=True)
IMGS=sorted('img/'+d+'/'+f for d in os.listdir('dist/img') for f in os.listdir('dist/img/'+d))
head='''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">
<title>Satzbuch</title>
<meta name="theme-color" content="#0d0f12">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Satzbuch">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-v2-180.png">
<link rel="icon" href="icon-v2-192.png">
</head>
<body>
'''
tail='''
<script>if('serviceWorker' in navigator){addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))}</script>
</body>
</html>
'''
open('dist/index.html','w',encoding='utf-8').write(head+body+tail)
json.dump({"name":"Satzbuch","short_name":"Satzbuch","lang":"de","start_url":"./","scope":"./","display":"standalone","background_color":"#0d0f12","theme_color":"#0d0f12",
 "icons":[{"src":"icon-v2-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-v2-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},open('dist/manifest.webmanifest','w'),indent=1)
open('dist/sw.js','w').write('''const C='satzbuch-v3';const F=['./','index.html','manifest.webmanifest','icon-v2-180.png','icon-v2-192.png','icon-v2-512.png'];const IM='''+json.dumps(IMGS)+''';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F).then(()=>c.addAll(IM).catch(()=>{}))));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))));self.clients.claim()});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
 e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html'))))});
''')
# icon: neon gradient dumbbell (turquoise -> violet) on graphite
def icon(n):
  S=1024
  bg=Image.new('RGB',(S,S),'#0d0f12')
  grad=Image.new('RGB',(S,S))
  a=(25,230,212);c=(176,90,255)
  px=grad.load()
  for y in range(S):
    for x in range(S):
      t=min(1,max(0,(x-140+(y-512)*0.25)/744))
      px[x,y]=tuple(int(a[i]+(c[i]-a[i])*t) for i in range(3))
  mask=Image.new('L',(S,S),0);d=ImageDraw.Draw(mask)
  d.rounded_rectangle((300,476,724,548),20,fill=255)
  for x0,w,h in [(210,90,420),(120,70,260)]:
    for side in (0,1):
      x=x0 if side==0 else S-x0-w
      d.rounded_rectangle((x,512-h//2,x+w,512+h//2),28,fill=255)
  bg.paste(grad,(0,0),mask)
  bg.resize((n,n),Image.LANCZOS).save(f'dist/icon-v2-{n}.png')
for n in (180,192,512): icon(n)
for f in os.listdir('dist'):
  if re.match(r'icon-\d+\.png',f): os.remove('dist/'+f)
print('ok')
