import re, os, shutil, html
SRC='/home/claude/warren1028/vibeology/public'
OUT='/home/claude/out/dist'
HERE='/home/claude/build'
BASE='https://www.beautifulvibemedspa.com/service/'
s=open(SRC+'/index.html',encoding='utf-8').read()

# ---- 1. intro: swap the old ring/orbit intro for the video-based one
a=s.find('/* ===== Opening animation'); b=s.find('</style>',a)
s=s[:a]+open(HERE+'/intro.css').read()+'\n'+s[b:]
s=re.sub(r'<div class="vi-intro" id="viIntro".*?</div></div>\s*','',s,count=1,flags=re.S)   # old overlay
d=s.find("<script>(function(){var d=document.documentElement,el=document.getElementById('viIntro')"); e=s.find('</script>',d)+9
s=s[:d]+'<script>'+open(HERE+'/intro.js').read()+'</script>'+s[e:]
overlay='<div class="vi-intro" id="viIntro" aria-hidden="true"><div class="vi-ring"></div><div class="vi-pos"><img class="vi-logo" src="img/logo.png" alt="" width="660" height="700"></div></div>'
s=re.sub(r'(<body[^>]*>)',lambda m:m.group(1)+overlay,s,count=1)

# ---- 2. paths (GitHub Pages, no site root)
s=s.replace('/brand/logo.png','img/logo.png')
imgs=set(re.findall(r'/images/[A-Za-z0-9_./-]+\.(?:jpg|jpeg|png|webp)',s))
s=re.sub(r'(?<=["\'(])/images/','images/',s)
os.makedirs(OUT+'/images',exist_ok=True)
for p in imgs:
    dst=OUT+p; os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy(SRC+p,dst)

# ---- 3. iframe-safe sizing (vh == whole iframe height inside Wix)
s=s.replace('height:72vh','height:640px').replace('height:75svh','height:560px')
s=s.replace('.lh .mm{position:fixed;inset:0;','.lh .mm{position:absolute;top:0;left:0;right:0;height:680px;')

# ---- 4. service links -> real Wix pages
MAP={'BOTOX &AMP; DYSPORT':('neurotoxin','overview'),'LIP FILLER':('dermal-fillers','lip-filler'),'CONTOURING':('dermal-fillers','cheek-filler'),
 'TEAR TROUGH':('dermal-fillers','under-eye-filler'),'BIO-STIMULATORS':('dermal-fillers','overview'),'NON-SURGICAL BBL':('dermal-fillers','full-face-contouring'),
 'PRP &AMP; PRF':('skin-rejuvenation','prp-prf-biofiller'),'MICRONEEDLING':('skin-rejuvenation','skinpen'),'CHEMICAL PEELS':('skin-rejuvenation','chemical-peels'),
 'SKIN BOOSTERS':('skin-rejuvenation','skin-boosters'),'HORMONE THERAPY':('wellness','hormone-therapy'),'WEIGHT LOSS':('wellness','medical-weight-loss'),
 'PEPTIDES':('wellness','peptide-consultation'),'IV THERAPY':('wellness','overview'),'WELLNESS SHOTS':('wellness','overview'),'HAIR RESTORATION':('skin-rejuvenation','prf-hair-restoration')}
FOOT={'Botox, Dysport, Letybo':('neurotoxin','overview'),'Lip Filler':('dermal-fillers','lip-filler'),'Contouring':('dermal-fillers','cheek-filler'),'Tear Trough':('dermal-fillers','under-eye-filler'),
 'Sculptra and Radiesse':('dermal-fillers','overview'),'PRP and PRF':('skin-rejuvenation','prp-prf-biofiller'),'SkinPen Microneedling':('skin-rejuvenation','skinpen'),
 'Chemical Peels':('skin-rejuvenation','chemical-peels'),'Skin Boosters':('skin-rejuvenation','skin-boosters'),'Hormone Therapy':('wellness','hormone-therapy'),
 'Medical Weight Loss':('wellness','medical-weight-loss'),'Peptides and IV':('wellness','peptide-consultation'),'Hair Restoration':('skin-rejuvenation','prf-hair-restoration')}
def lk(cat,tab,cls=''):
    return '<a%s href="%s%s" data-tab="%s" target="_top"'%(cls,BASE,cat,tab)
def ci(m):
    name=re.sub(r'<[^>]+>','',m.group(1).split('</span>')[-2] if False else m.group(1))
    key=None
    for k in MAP:
        if k in html.unescape(name).upper().replace('&','&AMP;'): key=k
    nm=re.findall(r'<b>([^<]+)</b>|([A-Z][A-Z &;-]+)$',m.group(1))
    return None
n_ci=0
def ci_sub(m):
    global n_ci
    body=m.group(1); txt=re.sub(r'<[^>]+>','|',body).split('|')[-2] if '|' in re.sub(r'<[^>]+>','|',body) else ''
    t=re.sub(r'<[^>]+>','|',body).strip('|').split('||')[-1].strip('|').upper()
    for k,(c,tb) in MAP.items():
        if k.replace('&AMP;','&')==html.unescape(t).strip():
            n_ci+=1; return lk(c,tb,' class="ci"')+'>'+body+'</a>'
    return m.group(0)
s=re.sub(r'<a class="ci" href="#svc">(.*?)</a>',ci_sub,s,flags=re.S)
n_ft=0
def ft_sub(m):
    global n_ft
    t=html.unescape(m.group(1))
    if t in FOOT:
        n_ft+=1; c,tb=FOOT[t]; return lk(c,tb)+'>'+m.group(1)+'</a>'
    return m.group(0)
s=re.sub(r'<a href="#svc">([^<]*)</a>',ft_sub,s)

# service picker button: follows the selected service
PICK={'Botox, Dysport and Letybo':('neurotoxin','overview'),'Lip Filler':('dermal-fillers','lip-filler'),'Cheek and Jawline Contouring':('dermal-fillers','cheek-filler'),
 'Tear Trough Filler':('dermal-fillers','under-eye-filler'),'Sculptra and Radiesse':('dermal-fillers','overview'),'Non-Surgical BBL':('dermal-fillers','full-face-contouring'),
 'PRP and PRF':('skin-rejuvenation','prp-prf-biofiller'),'SkinPen Microneedling':('skin-rejuvenation','skinpen'),'Chemical Peels':('skin-rejuvenation','chemical-peels'),
 'Skin Boosters':('skin-rejuvenation','skin-boosters'),'Hormone Therapy':('wellness','hormone-therapy'),'Medical Weight Loss':('wellness','medical-weight-loss'),
 'Peptide Therapy':('wellness','peptide-consultation'),'IV Therapy':('wellness','overview'),'Glutathione and NAD+':('wellness','overview'),'Hair Restoration':('skin-rejuvenation','prf-hair-restoration')}
def pk(m):
    nm=html.unescape(re.search(r'data-name="([^"]*)"',m.group(0)).group(1))
    c,tb=PICK[nm]; return m.group(0).replace('<button type="button"','<button type="button" data-cat="%s" data-gt="%s"'%(c,tb),1)
s=re.sub(r'<button type="button" data-slot-big="[^"]*"[^>]*>',pk,s)
s=s.replace('<a class="btn bp bs" href="#qz">Explore Botox, Dysport and Letybo','<a class="btn bp bs" data-tab="overview" target="_top" href="%sneurotoxin">Explore Botox, Dysport and Letybo'%BASE,1)
s=s.replace("apb.innerHTML='Explore '","apb.href='"+BASE+"'+b.getAttribute('data-cat');apb.setAttribute('data-tab',b.getAttribute('data-gt'));apb.innerHTML='Explore '",1)

# ---- 5. quiz: store the answers and send people to the right Wix page (form is pre-filled there)
SV={'Botox, Dysport and Letybo':('neurotoxin','overview')}; SV.update(PICK)
old="$('[data-qname]',qz).textContent=f[0].value.trim();$$('[data-qs],.qfo',qz).forEach(function(s){s.hidden=true});$('.qd',qz).hidden=false});"
assert old in s
new=("var sel=$$('[data-qs=\"1\"] .on',qz).map(function(b){return b.textContent.trim()}),tm=($$('[data-qs=\"2\"] .on',qz)[0]||{}).textContent||'';"
 "var MP="+str({k:list(v) for k,v in PICK.items()}).replace("'",'"')+",BASE='"+BASE+"',g=MP[sel[0]]||['neurotoxin','overview'];"
 "try{sessionStorage.setItem('vibe-quiz',JSON.stringify({service:sel.join(', '),timing:tm,fn:f[0].value.trim(),ln:f[1].value.trim(),ph:f[2].value.trim(),em:f[3].value.trim()}));sessionStorage.setItem('vibe-quiz-done','1');sessionStorage.setItem('vibe-tab',g[1])}catch(e){}"
 "$('[data-qname]',qz).textContent=f[0].value.trim();$$('[data-qs],.qfo',qz).forEach(function(s){s.hidden=true});$('.qd',qz).hidden=false;"
 "var q2=$('.qd p',qz);if(q2)q2.textContent='Taking you to your treatment page to finish booking...';"
 "setTimeout(function(){var a=document.createElement('a');a.href=BASE+g[0];a.target='_top';document.body.appendChild(a);a.click()},900)});")
s=s.replace(old,new,1)
# remember the tab when a service link is clicked
s=s.replace('</body>','<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[data-tab]");if(a){try{sessionStorage.setItem("vibe-tab",a.getAttribute("data-tab"))}catch(x){}}},true);</script></body>',1)

# ---- 6. GHL consultation form (kept from the working site), placed before the FAQ
h=open(OUT+'/../dist/home.html',encoding='utf-8').read() if os.path.exists(OUT+'/home.html') and 'leadconnectorhq' in open(OUT+'/home.html',encoding='utf-8').read() else None
ghl=open(HERE+'/ghl_iframe.html',encoding='utf-8').read()
form=('<section class="gf rvl" id="inquiry"><h2>Request a <em>Consultation</em></h2><p>Tell us what you would like to improve and our team will follow up.</p>'
      '<div class="gfb">'+ghl+'</div></section>')
css=('.lh .gf{max-width:820px;margin:0 auto;padding:72px 20px 24px;text-align:center}.lh .gf h2{font-family:"Playfair Display",serif;font-weight:400;font-size:clamp(30px,4vw,46px);margin:0 0 10px}'
     '.lh .gf h2 em{font-style:italic;color:var(--gold,#B99354)}.lh .gf p{color:#6b625a;margin:0 0 24px}.lh .gfb{background:#fff;border:1px solid #E9DFD5;border-radius:28px;padding:14px;box-shadow:0 18px 50px rgba(80,73,66,.08)}'
     '.lh .gfb iframe{width:100%;border:0;border-radius:18px;min-height:1172px}')
s=s.replace('</style>',css+'</style>',1) if '</style>' in s else s
i=s.find('<section class="fq rvl">'); assert i>0
s=s[:i]+form+'\n'+s[i:]
# prefill GHL from the quiz if people come back
s=s.replace('</body>','<script>(function(){try{var f=document.getElementById("inline-dj5cw3lgQYKLa57VIpmu"),d=JSON.parse(sessionStorage.getItem("vibe-quiz")||"null");if(d&&f){var u=new URL(f.src);u.searchParams.set("service",d.service);u.searchParams.set("timing",d.timing);u.searchParams.set("first_name",d.fn);u.searchParams.set("last_name",d.ln);u.searchParams.set("phone",d.ph);u.searchParams.set("email",d.em);f.src=u.toString()}}catch(e){}})();</script></body>',1)


# ---- 7. MOBILE LAYER (<=700px): follows the client's mobile mock. Desktop is untouched.
TILES=[('Fine Lines','neurotoxin','overview','photo-3985311.jpg'),('Enhance Features','dermal-fillers','lip-filler','photo-34220532.jpg'),
 ('Improve Texture','skin-rejuvenation','skinpen','photo-29648626.jpg'),('Even Skin Tone','skin-rejuvenation','chemical-peels','photo-3985329.jpg'),
 ('Stimulate Collagen','dermal-fillers','overview','photo-38924315.jpg'),('Feel Your Best','wellness','overview','photo-7088834.jpg')]
shutil.copy(SRC+'/images/skin-serum.jpg',OUT+'/images/skin-serum.jpg')
tiles=''.join('<a class="bc" href="%s%s" data-tab="%s" target="_top"><img src="images/treatments/%s" alt="" loading="lazy"><span>%s</span></a>'%(BASE,c,tb,ph,n) for n,c,tb,ph in TILES)
mob_hero=('<div class="mh"><h2>Refined Aesthetics. Real Results.</h2><p>Personalized treatments for natural, radiant confidence.</p>'
          '<a class="btn bp" href="#qz">Book Your Consultation <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div>')
i=s.find('Claim Offer'); j=s.find('</a></div>',i)+4
s=s[:j]+mob_hero+s[j:]
mob_blocks=('<section class="mc"><h2>Browse by Concern</h2><div class="bcr">'+tiles+'</div></section>')
k=s.find('<div class="strip">'); s=s[:k]+mob_blocks+s[k:]
goals=('<a class="mg" href="#qz"><img src="images/skin-serum.jpg" alt=""><span><b>Your Goals. Your Glow.</b><small>Personalized treatments tailored to you.</small></span></a>')
s=s[:k]+goals+s[k:] if False else s.replace(mob_blocks,mob_blocks+goals,1)
MCSS="""
.lh .mh,.lh .mc,.lh .mg{display:none}
@media(max-width:700px){
.lh .hd .hr .btn{display:none}
.lh .hd .hr .bell{display:inline-flex}
.lh .hero{display:flex;flex-direction:column;gap:14px}
.lh .hc{height:268px;min-height:0;max-height:none;border-radius:22px;padding:22px 18px;justify-content:center;align-items:flex-start;text-align:left;background:linear-gradient(110deg,#F1E6DA 0%,#E9DFD5 55%,#E2D2C2 100%);color:#2b2622}
.lh .hc::after{display:none}
.lh .hc>img{left:auto;right:0;top:0;width:58%;height:100%;object-fit:cover;object-position:50% 20%;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 9%);mask-image:linear-gradient(90deg,transparent 0,#000 9%)}
.lh .hc .ey,.lh .hc h1,.lh .hc .fn,.lh .hc>.btn{display:none}
.lh .hc .mh{display:block;position:relative;z-index:2;max-width:50%}
.lh .mh h2{font-family:"Playfair Display",serif;font-style:italic;font-weight:400;font-size:clamp(21px,6.4vw,27px);line-height:1.08;margin:0;color:#2b2622}
.lh .mh p{margin:10px 0 0;font-size:12.5px;line-height:1.4;color:#3a342e}
.lh .mh .btn{margin-top:12px;height:40px;padding:0 14px;font-size:12.5px;gap:8px;align-self:flex-start;white-space:nowrap}
.lh .qz{order:2;display:flex;flex-direction:column;background:#F9F5F0;border:1px solid #E9DFD5;border-radius:22px;padding:18px 16px 18px}
.lh .qz .qfo{display:contents}
.lh .qz .qfo>div:first-child{order:-1;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 0 10px}
.lh .qz .qfo .qbar{margin:0;width:42%;height:6px;background:#fff}
.lh .qz .qfo .qnav{order:99;width:100%;margin-top:14px;display:flex;gap:10px}
.lh .qz .qnav .qn{flex:1;height:52px;border-radius:999px;justify-content:center;font-size:17px}
.lh .qz h2{font-size:22px;line-height:1.25;font-family:Outfit,sans-serif}
.lh .qz .qo{max-height:278px;overflow-y:auto;gap:8px;margin-top:12px}
.lh .qz .qo button{flex:none;min-height:60px;background:#FBF8F4;border:1px solid #E5DACD;border-radius:12px;padding:8px 12px}
.lh .qz .qo button.on{border-color:#8DAAAE;background:#EEF3F3}
.lh .qz .qo.t2{max-height:none}
.lh .mc{display:block;padding:8px 2px 0}
.lh .mc h2{font-family:"Playfair Display",serif;font-style:italic;font-weight:400;font-size:26px;margin:6px 0 14px}
.lh .bcr{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;padding-bottom:4px}
.lh .bcr::-webkit-scrollbar{display:none}
.lh .bc{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;font-size:11px;line-height:1.15;color:#2b2622;text-decoration:none}
.lh .bc img{width:100%;aspect-ratio:1;height:auto;border-radius:50%;object-fit:cover;box-shadow:0 4px 14px rgba(80,73,66,.15)}
.lh .mg{display:flex;align-items:center;gap:0;margin:18px 0 6px;border-radius:18px;overflow:hidden;background:linear-gradient(110deg,#F1E6DA,#EADFD2);text-decoration:none;color:#2b2622;min-height:96px}
.lh .mg img{width:34%;height:96px;object-fit:cover}
.lh .mg span{padding:12px 16px;display:flex;flex-direction:column;gap:4px}
.lh .mg b{font-family:"Playfair Display",serif;font-style:italic;font-weight:400;font-size:21px}
.lh .mg small{font-size:13px;color:#4a433c}
}
"""
s=s.replace('</style>',MCSS+'</style>',1)
s=s.replace('</body>','<script>(function(){var b=document.querySelector(".lh .bell");if(b){b.style.cursor="pointer";b.addEventListener("click",function(){var o=document.getElementById("offers");if(o)o.scrollIntoView({behavior:"smooth"})})}})();</script></body>',1)


# ---- 8. no opening animation on phones / small windows
old='if(!sessionStorage.getItem("vibe-intro")&&!/[?&]nointro/.test(location.search))'
assert old in s
s=s.replace(old,'if(!sessionStorage.getItem("vibe-intro")&&!/[?&]nointro/.test(location.search)&&!(window.matchMedia&&matchMedia("(max-width:700px)").matches))',1)

open(OUT+'/home.html','w',encoding='utf-8').write(s)
print('ci',n_ci,'foot',n_ft,'images',len(imgs),'size',len(s))
