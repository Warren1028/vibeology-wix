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
os.makedirs(OUT+'/images/mobile',exist_ok=True)
for _f in os.listdir(HERE+'/assets_mobile'): shutil.copy(HERE+'/assets_mobile/'+_f,OUT+'/images/mobile/'+_f)
tiles=''.join('<a class="bc" href="%s%s" data-tab="%s" target="_top"><img src="images/mobile/concern-%d.jpg" alt="" loading="lazy"><span>%s</span></a>'%(BASE,c,tb,k+1,n) for k,(n,c,tb,ph) in enumerate(TILES))
mob_hero=('<img class="mhi" src="images/letybonew.jpg" alt="" width="626" height="516"><div class="mh"><h2>Refined Aesthetics. Real Results.</h2><p>Personalized treatments for natural, radiant confidence.</p>'
          '<a class="btn bp" href="#qz">Book Your Consultation <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div>')
i=s.find('Claim Offer'); j=s.find('</a></div>',i)+4
s=s[:j]+mob_hero+s[j:]
mob_blocks=('<section class="mc"><h2>Browse by Concern</h2><div class="bcr">'+tiles+'</div></section>')
k=s.find('<div class="strip">'); s=s[:k]+mob_blocks+s[k:]
goals=('<a class="mg" href="#qz"><img src="images/mobile/goals.jpg" alt=""><span><b>Your Goals. Your Glow.</b><small>Personalized treatments tailored to you.</small></span></a>')
s=s[:k]+goals+s[k:] if False else s.replace(mob_blocks,mob_blocks+goals,1)
MCSS="""
.lh .mh,.lh .mc,.lh .mg,.lh .mhi{display:none}
@media(max-width:700px){
.lh{background:linear-gradient(180deg,#FBF8F4 0%,#F5EEE6 38%,#FBF8F4 100%)}
.lh .hd{background:rgba(251,248,244,.92);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.lh .hd .mx{height:64px}
.lh .hd .vm{display:none}
.lh .lg img{height:30px}
.lh .hd .hr .btn{display:none}
.lh .hd .hr{gap:6px}
.lh .hd .hr .bell{display:inline-grid;border:0;background:none;box-shadow:none;width:36px;height:36px;color:#2b2622}
.lh .hd .hr .bell svg{width:24px;height:24px}
.lh .hd .hr .bell i{top:4px;right:6px;width:7px;height:7px}
.lh .hd .mb{border:0;background:none;width:40px;height:40px}
.lh .hero{display:flex;flex-direction:column;gap:16px}
.lh .hc{height:232px;min-height:0;max-height:none;border-radius:22px;padding:18px 16px;justify-content:center;align-items:flex-start;text-align:left;color:#2b2622;
 background:radial-gradient(120% 140% at 12% 0%,#FBF3EA 0%,#F0E3D6 48%,#E7D6C5 100%);box-shadow:0 18px 40px rgba(120,96,70,.16),inset 0 1px 0 rgba(255,255,255,.7)}
.lh .hc::after{display:none}
.lh .hc>img[data-slot=hero],.lh .hc .ey,.lh .hc h1,.lh .hc .fn,.lh .hc>.btn{display:none}
.lh .hc>.mhi{display:block;position:absolute;left:auto!important;right:-46px!important;top:0;bottom:auto;height:100%;width:auto;max-width:none;object-fit:cover;-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 22%);mask-image:linear-gradient(90deg,transparent 0,#000 22%)}
.lh .hc .mh{display:block;position:relative;z-index:2;max-width:56%}
.lh .mh h2{font-family:"Playfair Display",serif;font-style:italic;font-weight:400;font-size:clamp(19px,5.6vw,24px);line-height:1.08;margin:0;max-width:52%;color:#2b2622;text-shadow:0 1px 10px rgba(246,238,228,.9)}
.lh .mh p{margin:8px 0 0;font-size:11.5px;line-height:1.35;color:#3a342e;max-width:42%}
.lh .mh .btn{margin-top:12px;height:34px;padding:0 14px;font-size:11.5px;gap:6px;align-self:flex-start;white-space:nowrap;background:linear-gradient(180deg,#9DB9BC,#7C9DA1);box-shadow:0 8px 18px rgba(111,151,156,.35)}
.lh .mh .btn svg{width:14px;height:14px}
.lh .qz{order:2;display:flex;flex-direction:column;background:linear-gradient(180deg,#FFFDFB,#F8F1E9);border:1px solid #EADFD2;border-radius:22px;padding:16px 14px 16px;box-shadow:0 14px 34px rgba(120,96,70,.10)}
.lh .qz .qfo{display:contents}
.lh .qz .qfo>div:first-child{order:-1;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:0 0 8px}
.lh .qz .qst{font-size:13px;font-weight:500}
.lh .qz .qfo .qbar{margin:0;width:42%;height:5px;background:#fff}
.lh .qz .qfo .qnav{order:99;width:100%;margin-top:12px;display:flex;gap:10px}
.lh .qz .qnav .qn{flex:1;height:50px;border-radius:999px;justify-content:center;font-size:16px;background:linear-gradient(180deg,#9DB9BC,#7C9DA1);box-shadow:0 10px 22px rgba(111,151,156,.32)}
.lh .qz h2{font-size:19px;line-height:1.25;font-family:Outfit,sans-serif}
.lh .qz .qo{max-height:226px;overflow-y:auto;gap:8px;margin-top:10px}
.lh .qz .qo button{flex:none;min-height:56px;background:#FFFEFC;border:1px solid #E7DCCF;border-radius:12px;padding:6px 12px;box-shadow:0 2px 6px rgba(120,96,70,.06)}
.lh .qz .qo button img{width:44px;height:44px}
.lh .qz .qo button.on{border-color:#8DAAAE;background:#EEF3F3}
.lh .qz .qo.t2{max-height:none}
.lh .mc{display:block;padding:10px 2px 0}
.lh .mc h2{font-family:"Playfair Display",serif;font-style:italic;font-weight:400;font-size:24px;margin:4px 0 14px}
.lh .bcr{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;padding-bottom:4px}
.lh .bc{display:flex;flex-direction:column;align-items:center;gap:7px;text-align:center;font-size:10.5px;line-height:1.15;color:#2b2622;text-decoration:none}
.lh .bc img{width:100%;aspect-ratio:1;height:auto;border-radius:50%;object-fit:cover;border:2px solid #fff;box-shadow:0 6px 14px rgba(120,96,70,.22)}
.lh .mg{display:flex;align-items:center;margin:16px 0 6px;border-radius:18px;overflow:hidden;background:linear-gradient(110deg,#F6EBDD,#EFE0D0);text-decoration:none;color:#2b2622;min-height:92px;box-shadow:0 10px 24px rgba(120,96,70,.12)}
.lh .mg img{width:38%;height:92px;object-fit:cover;-webkit-mask-image:linear-gradient(90deg,#000 70%,transparent);mask-image:linear-gradient(90deg,#000 70%,transparent)}
.lh .mg span{padding:10px 14px;display:flex;flex-direction:column;gap:4px}
.lh .mg b{font-family:"Playfair Display",serif;font-style:italic;font-weight:400;font-size:20px}
.lh .mg small{font-size:12.5px;color:#4a433c}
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
