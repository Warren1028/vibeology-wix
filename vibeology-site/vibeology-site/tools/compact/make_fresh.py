"""Make every page refresh itself when a cached (stale) copy is shown.
The file stays plain X.html. On load it re-fetches itself with no-store; if the
fresh copy has a different build id it swaps it in. No extra files, no ?v= needed."""
import sys,glob,hashlib,re
D=sys.argv[1]
JS='''<meta name="build" content="%s"><script>(function(){try{if(window.__fr||!window.fetch)return;window.__fr=1;var m=document.querySelector('meta[name=build]'),id=m&&m.content;
var u=location.pathname+(location.search?location.search+"&":"?")+"_f="+Date.now();
fetch(u,{cache:"no-store"}).then(function(r){return r.ok?r.text():""}).then(function(t){var x=t.match(/<meta name="build" content="([^"]+)"/);if(x&&x[1]!==id){document.open();document.write(t);document.close()}}).catch(function(){})}catch(e){}})()</script>'''
for f in sorted(glob.glob(D+'/*.html')):
    s=open(f,encoding='utf-8').read()
    s=re.sub(r'<meta name="build" content="[^"]*"><script>\(function\(\)\{try\{if\(window\.__fr.*?</script>','',s,flags=re.S)
    bid=hashlib.sha1(s.encode()).hexdigest()[:10]
    s=s.replace('<head>','<head>'+JS%bid,1) if '<head>' in s else re.sub(r'(<head[^>]*>)',lambda m:m.group(1)+JS%bid,s,count=1)
    open(f,'w',encoding='utf-8').write(s); print(f.split('/')[-1],bid)
