"""Turn each dist page into a tiny always-fresh loader.
X.html  -> loader (stable, never changes, so caches can't hold stale content)
X-app.html -> the real page (fetched with cache:'no-store' on every visit)"""
import os,sys,glob
D=sys.argv[1]
LOADER='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>VIBEology Medspa</title>
<style>html,body{margin:0;background:#FAFAF8}</style></head><body>
<script>(function(){var u="%s?t="+Date.now();fetch(u,{cache:"no-store"}).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){document.open();document.write(t);document.close()}).catch(function(){location.replace("%s")})})()</script>
<noscript><meta http-equiv="refresh" content="0;url=%s"></noscript></body></html>'''
for f in sorted(glob.glob(D+'/*.html')):
    n=os.path.basename(f)
    if n.endswith('-app.html'): continue
    app=n[:-5]+'-app.html'
    os.replace(f,D+'/'+app)
    open(f,'w',encoding='utf-8').write(LOADER%(app,app,app))
    print(n,'->',app)
