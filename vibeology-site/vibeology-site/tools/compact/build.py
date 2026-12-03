#!/usr/bin/env python3
"""Build the compact VIBEology site: home + 4 category pages (neurotoxin, dermal-fillers,
skin-rejuvenation, wellness). Treatment content is merged in from the old per-treatment pages.
Usage: build.py <old dist dir> <vibeology (vercel) repo public dir> <out dir>"""
import re, os, sys, json, shutil, html
from bs4 import BeautifulSoup
from PIL import Image

SRC, VER, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SITE = 'https://www.beautifulvibemedspa.com/'
BASE = SITE + 'service/'
FORM_ID = 'dj5cw3lgQYKLa57VIpmu'
STRIP = re.compile(r'data:[a-z/+]+;base64,[A-Za-z0-9+/=]{2000,}')

# ---------------------------------------------------------------- structure
CATS = {
 'neurotoxin': dict(label='Neurotoxin', ov='neurotoxin-main', photo='photo-3985311.jpg',
   tabs=[('forehead','Forehead Lines'),('neurotoxin-for-frown-lines-11s','Frown Lines (11s)'),("neurotoxin-for-crow-s-feet",'Crow’s Feet'),
         ('neurotoxin-for-bunny-lines','Bunny Lines'),('neurotoxin-for-brow-lift','Brow Lift'),('neurotoxin-for-lip-flip','Lip Flip'),
         ('neurotoxin-for-upper-lip-lines','Upper Lip Lines'),('neurotoxin-for-gummy-smile','Gummy Smile'),('neurotoxin-for-mouth-corners-dao','Mouth Corners (DAO)'),
         ('neurotoxin-for-chin-dimpling','Chin Dimpling'),('neurotoxin-for-masseter-jawline','Masseter & Jawline'),('neurotoxin-for-neck-bands','Neck Bands'),
         ('neurotoxin-for-nose-movement','Nose Movement'),('neurotoxin-for-barbie-tox-trap-tox','Barbie Tox (Trap Tox)'),
         ('neurotoxin-for-underarm-sweating','Underarm Sweating'),('neurotoxin-for-hand-sweating-palms','Hand Sweating (Palms)')]),
 'dermal-fillers': dict(label='Dermal Fillers', ov='dermal-fillers', photo='photo-34220532.jpg',
   tabs=[('lip-filler','Lip Filler'),('cheek-filler','Cheek Filler'),('chin-filler','Chin Filler'),('jawline-filler','Jawline Filler'),
         ('under-eye-filler','Under-Eye Filler'),('smile-lines','Smile Line Filler'),('marionette-lines','Marionette Line Filler'),('full-face-contouring','Full-Face Contouring')]),
 'skin-rejuvenation': dict(label='Skin & Regenerative', ov='skin-rejuvenation', photo='photo-29648626.jpg',
   tabs=[('skinpen','SkinPen Microneedling'),('microneedling-peel','Microneedling + Peel'),('chemical-peels','Chemical Peels'),('dermamelan','Dermamelan'),
         ('skin-boosters','Skin Boosters'),('pcl-skin-booster','PCL Skin Booster'),('salmon-dna-booster','Salmon DNA (PN) Booster'),
         ('prp-prf-biofiller','PRP, PRF & Biofiller'),('prf-hair-restoration','PRF Hair Restoration'),('skin-add-ons','Add-Ons'),('skin-learn','Skin Care FAQ')]),
 'wellness': dict(label='Wellness', ov='wellness', photo='photo-7088834.jpg',
   tabs=[('hormone-therapy','Hormone Therapy'),('medical-weight-loss','Medical Weight Loss'),('peptide-consultation','Peptide Consultation')]),
}
ORDER = ['neurotoxin', 'dermal-fillers', 'skin-rejuvenation', 'wellness']

# 15 home tiles / quiz services: (label, tagline, category, tab id, photo)
SERVICES = [
 ('Neurotoxin (Botox, Dysport, Letybo)', 'Relax Fine Lines', 'neurotoxin', 'overview', 'photo-3985311.jpg'),
 ('Lip Filler', 'Softer, Fuller Lips', 'dermal-fillers', 'lip-filler', 'photo-34220532.jpg'),
 ('Cheek Filler', 'Sculpt Your Profile', 'dermal-fillers', 'cheek-filler', 'photo-34220525.jpg'),
 ('Jawline Filler', 'Define Your Jawline', 'dermal-fillers', 'jawline-filler', 'photo-38924315.jpg'),
 ('Under-Eye Filler', 'Brighter Under-Eyes', 'dermal-fillers', 'under-eye-filler', 'photo-3373716.jpg'),
 ('Full-Face Contouring', 'Balanced Features', 'dermal-fillers', 'full-face-contouring', 'photo-7772643.jpg'),
 ('SkinPen Microneedling', 'Smooth Texture', 'skin-rejuvenation', 'skinpen', 'photo-29648626.jpg'),
 ('Chemical Peels', 'Even Your Tone', 'skin-rejuvenation', 'chemical-peels', 'photo-3985329.jpg'),
 ('Skin Boosters', 'Lit-From-Within Glow', 'skin-rejuvenation', 'skin-boosters', 'photo-4093364.jpg'),
 ('PRP, PRF & Biofiller', 'Natural Renewal', 'skin-rejuvenation', 'prp-prf-biofiller', 'photo-4047150.jpg'),
 ('Dermamelan', 'Clearer, Even Skin', 'skin-rejuvenation', 'dermamelan', 'photo-4266939.jpg'),
 ('Hormone Therapy', 'Feel Like Yourself', 'wellness', 'hormone-therapy', 'photo-7088834.jpg'),
 ('Medical Weight Loss', 'Sustainable Results', 'wellness', 'medical-weight-loss', 'photo-31216063.jpg'),
 ('Peptide Consultation', 'Recover Better', 'wellness', 'peptide-consultation', 'photo-3952236.jpg'),
 ('PRF Hair Restoration', 'Thicker Hair', 'skin-rejuvenation', 'prf-hair-restoration', 'photo-27138340.jpg'),
]

# slug (as used in old links) -> (category, tab)
LINK = {}
for cat, c in CATS.items():
    LINK[cat] = (cat, 'overview')
    LINK[c['ov']] = (cat, 'overview')
    for tid, _ in c['tabs']:
        LINK[tid] = (cat, tid)
LINK.update({'neurotoxins': ('neurotoxin', 'overview'), 'dysport': ('neurotoxin', 'overview'), 'letybo': ('neurotoxin', 'overview'),
             'biostimulators': ('dermal-fillers', 'overview'), 'radiesse': ('dermal-fillers', 'overview'), 'sculptra': ('dermal-fillers', 'overview')})

# ---------------------------------------------------------------- helpers
def load(stem):
    s = open(os.path.join(SRC, stem + '.html'), encoding='utf-8').read()
    return s, BeautifulSoup(STRIP.sub('DATA', s), 'html.parser')

def txt(el):
    return re.sub(r'\s+', ' ', el.get_text(' ', strip=True)) if el else ''

def fix_links(el, cat):
    for a in el.find_all('a', href=True):
        h = a['href']
        if h in ('#pricing',):
            a['href'] = '#inquiry'
        if h.startswith('#') or h.startswith('tel:') or h.startswith('mailto:'):
            continue
        m = re.match(r'https?://www\.beautifulvibemedspa\.com/service/([^#?/]+)', h)
        if m:
            slug = m.group(1)
            if slug == 'pricing':
                a['href'] = '#inquiry'; a.attrs.pop('target', None); continue
            tgt = LINK.get(slug)
            if tgt and tgt[0] == cat:
                a['href'] = '#' + tgt[1]; a['data-go'] = tgt[1]; a.attrs.pop('target', None)
            elif tgt:
                a['href'] = BASE + tgt[0]; a['target'] = '_top'; a['data-tab'] = tgt[1]
            else:
                a['href'] = SITE; a['target'] = '_top'
        elif h.rstrip('/') == SITE.rstrip('/'):
            a['target'] = '_top'

def extract(stem, cat, overview=False):
    """Return dict(name, eyebrow, intro_html, body_html, safety_html, title, desc)."""
    raw, b = load(stem)
    wrap = b.select_one('div.wrap') or b.body
    top = wrap.select_one('div.top')
    hero = top.select_one('.hero') if top else None
    pick = top.select_one('.pick') if top else None
    name = txt(hero.find('h1')) if hero and hero.find('h1') else stem
    eyebrow = txt(hero.select_one('.eyebrow-light')) if hero else ''
    intro = ''
    if pick:
        for t in pick.select('.tiles, a.btn, a.ghost, script'):
            t.decompose()
        for d in pick.find_all('div'):
            if not d.get_text(strip=True) and not d.find('img'):
                d.decompose()
        for p in pick.find_all('p'):
            st = p.get('style', '')
            if 'font-size:12px' in st and ('licensed' in p.get_text() or 'Every' in p.get_text()):
                pass
        for t in pick.find_all(True):
            t.attrs.pop('style', None)
        for p in pick.find_all('p'):
            if not p.get_text(strip=True):
                p.decompose()
        fix_links(pick, cat)
        intro = pick.decode_contents()
    body, safety = [], ''
    for x in wrap.find_all(recursive=False):
        cls = x.get('class') or []
        if x is top:
            continue
        if x.get('id') in ('inquiry', 'pricing') or 'price' in cls or 'next' in cls:
            continue
        if 'safety' in cls:
            for t in x.find_all(True):
                t.attrs.pop('style', None)
            safety = x.decode_contents(); continue
        if x.name == 'div' and x.get('id') and not x.get_text(strip=True) and not x.find(True):
            body.append(str(x)); continue
        if x.name == 'section':
            h = x.find(['h2', 'h3'])
            if h and re.match(r'Pair It With|Request a Consultation', txt(h)):
                continue
            for t in x.select('.photo, .ba, script, iframe, .hero'):
                t.decompose()
            if not x.get_text(strip=True):
                continue
            fix_links(x, cat)
            body.append(str(x))
    title = txt(b.title) if b.title else name
    md = b.find('meta', attrs={'name': 'description'})
    return dict(name=name, eyebrow=eyebrow, intro=intro, body=''.join(body), safety=safety, title=title,
                desc=md['content'] if md else '')

def img(src, dst, w, q=74):
    im = Image.open(src).convert('RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, 'img', dst), 'JPEG', quality=q, optimize=True, progressive=True)

# ---------------------------------------------------------------- assets
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
shutil.copy(os.path.join(VER, 'brand', 'logo.png'), os.path.join(OUT, 'img', 'logo.png'))
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wordmark.png'), os.path.join(OUT, 'img', 'wordmark.png'))
T = os.path.join(VER, 'images', 'treatments')
for _, _, _, _, ph in SERVICES:
    img(os.path.join(T, ph), 't-' + ph, 460)
for cat, c in CATS.items():
    img(os.path.join(T, c['photo']), 'hero-' + cat + '.jpg', 1000, 72)
img(os.path.join(VER, 'images', 'letybonew.jpg'), 'hero-home.jpg', 1000, 72)
img(os.path.join(SRC, '..', 'assets', 'provider-sharon-suh.jpg'), 'sharon-suh.jpg', 640, 76)

# ---------------------------------------------------------------- shared css/js
OLD_CSS = re.search(r'<style>(.*?)</style>', open(os.path.join(SRC, 'lip-filler.html'), encoding='utf-8').read(), re.S).group(1)
OLD_CSS = STRIP.sub('none', OLD_CSS)
OLD_CSS = re.sub(r'url\(none\)', 'none', OLD_CSS)
# the old header/hero/pick blocks are replaced by the new ones below; keep the content classes
FORM_TAG = re.search(r'<iframe[^>]*id="inline-%s"[^>]*></iframe>' % FORM_ID, load('lip-filler')[0]).group(0)

BRAND_CSS = r'''
/* ===== VIBEology brand layer (palette from the client brand sheet) ===== */
:root{--ivory:#F6F2ED;--nude:#E9DFD5;--sand:#D2C6B7;--champ:#D0AD74;--gold:#B99354;--blue:#A8BEC1;--blue-d:#8DAAAE;--black:#0B0A09;--espresso:#504942;--sage:#AEB9AD;--blush:#D9AAA1;
--peach:var(--blue-d);--ink:#1A1714;--mint:#F0E9E0;--muted:#504942;--line:#E4DACD;--sans:"Outfit",system-ui,-apple-system,"Segoe UI",Arial,sans-serif;--serif:"Playfair Display",Georgia,serif}
body{font-family:var(--sans);background:#fff;color:var(--ink);overflow-x:hidden}
h1,h2,h3,h4{font-family:var(--sans);font-weight:500}
h1{font-size:44px}h2{font-size:32px}
em{font-family:var(--serif);font-style:italic;font-weight:400;color:var(--gold)}
.btn{background:linear-gradient(90deg,#9DB6BA,var(--blue-d));color:#fff;box-shadow:0 12px 26px -14px rgba(141,170,174,.7);font-family:var(--sans)}
.btn.alt{background:#fff;color:var(--ink);box-shadow:none;border:1px solid var(--line)}
.ghost{border-color:var(--blue-d);color:var(--espresso)}.ghost:hover{background:var(--ivory)}
.mint{background:var(--mint)}.blush{background:var(--ivory)}
.card{border-radius:22px}
.eyebrow{color:var(--gold)}
.wrap{max-width:1180px}
/* header */
.tb{background:var(--nude);font-size:12.5px}.tb>div{max-width:1180px;margin:0 auto;padding:7px 40px;display:flex;justify-content:space-between;gap:12px}
.hd{position:sticky;top:0;z-index:40;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.hd>div{max-width:1180px;margin:0 auto;padding:0 40px;height:78px;display:flex;align-items:center;justify-content:space-between;gap:20px}
.hd .lg img{height:44px;width:auto;display:block}
.hd nav{display:flex;gap:34px;font-size:15px;color:var(--espresso)}
.hd nav a{padding:6px 0;border-bottom:2px solid transparent}.hd nav a:hover,.hd nav a.on{color:var(--ink);border-bottom-color:var(--champ)}
.hd .btn{padding:11px 22px;font-size:14px}
.mb{display:none;width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:#fff;align-items:center;justify-content:center;cursor:pointer}
.mb span{display:block;width:18px;height:1.5px;background:var(--ink);box-shadow:0 6px 0 var(--ink),0 -6px 0 var(--ink)}
.mm{display:none;position:fixed;inset:0;z-index:90;background:#fff;padding:20px;flex-direction:column;overflow:auto}.mm.on{display:flex}
.mm .x{align-self:flex-end;width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:#fff;font-size:22px;cursor:pointer}
.mm a{font-size:22px;padding:14px 0;border-bottom:1px solid var(--line)}.mm .btn{margin-top:22px;color:#fff;border:0;font-size:16px}
/* hero card */
.hc{position:relative;border-radius:26px;overflow:hidden;min-height:520px;display:flex;align-items:flex-end;background:var(--blue) center/cover no-repeat;margin-top:22px}
.hc::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(11,10,9,.8),rgba(11,10,9,.22) 62%,rgba(11,10,9,.06))}
.hc .in{position:relative;z-index:1;color:#fff;padding:40px;max-width:640px}
.hc h1{color:#fff;margin:6px 0 12px}.hc h1 em{color:#EBD3A3}.hc p{color:#f4f1ec;font-size:17px;margin-bottom:22px}
.hc .eb{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#f4f1ec}
.hc .btn{box-shadow:none}
/* tabs */
.tabs{display:flex;gap:10px;overflow-x:auto;padding:4px 2px 14px;margin:26px 0 8px;scrollbar-width:thin;-webkit-overflow-scrolling:touch}
.tabs button{flex:none;font:500 14px var(--sans);color:var(--espresso);background:#fff;border:1px solid var(--blue);border-radius:999px;padding:10px 18px;cursor:pointer;white-space:nowrap}
.tabs button.on{background:linear-gradient(90deg,#9DB6BA,var(--blue-d));color:#fff;border-color:transparent}
.panel-x{display:none;animation:fadeup .4s ease both}.panel-x.on{display:block}
@keyframes fadeup{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.ptop{display:grid;grid-template-columns:1fr 1.15fr;gap:20px;margin-top:10px}
.ptop .ttl{background:var(--ivory);border-radius:22px;padding:40px;display:flex;flex-direction:column;justify-content:flex-end;min-height:300px}
.ptop .ttl .eb{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold);margin-bottom:10px}
.ptop .ttl h2{font-size:38px;line-height:1.1}
.ptop .pick{padding:34px;border:1px solid var(--line);border-radius:22px;background:#fff}
.ptop .pick p{color:var(--ink);font-size:15px;margin-bottom:12px}.ptop .pick ul{margin:0 0 20px 18px;color:var(--muted);line-height:1.9}
.ptop .pick .btn{margin-top:6px}
.panel-x section{margin:44px 0}
.panel-x .safety{margin-top:36px}
/* form + footer blocks */
.next{background:var(--black)}.next p{color:#e9dfd5}.next .btn.alt{color:var(--ink)}
.safety{background:var(--ivory)}
.ft{border-top:1px solid var(--line);margin-top:30px;padding:22px 0 40px;font-size:12px;color:var(--muted);display:flex;gap:18px;flex-wrap:wrap;justify-content:space-between}
/* home */
.quiz{background:#fff;border:1px solid var(--line);border-radius:22px;padding:30px;max-width:760px;margin:26px auto 0;box-shadow:0 20px 40px -30px rgba(80,73,66,.35)}
.quiz h3{font-size:24px;margin-bottom:6px}
.quiz .opts{display:grid;gap:10px;margin:18px 0;max-height:420px;overflow:auto;padding:2px}
.quiz .opt{display:flex;align-items:center;gap:14px;text-align:left;font:500 15px var(--sans);color:var(--ink);background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px 14px 8px 8px;cursor:pointer}
.quiz .opt img{width:44px;height:44px;border-radius:50%;object-fit:cover;flex:none}
.quiz .opt:hover{border-color:var(--blue)}.quiz .opt.sel{border-color:var(--blue-d);background:var(--ivory)}
.quiz .row{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-top:8px}
.quiz .stp{font-size:14px;font-weight:600}
.quiz .bar{height:4px;background:var(--nude);border-radius:4px;flex:1;max-width:120px;margin-left:12px}.quiz .bar i{display:block;height:100%;background:var(--blue-d);border-radius:4px;transition:width .4s}
.quiz .btn[disabled]{opacity:.45;cursor:default}
.quiz .fld{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:16px 0 8px}.quiz .fld .full{grid-column:1/-1}
.quiz input{font:inherit;padding:14px 16px;border:1px solid var(--line);border-radius:12px;width:100%}.quiz input:focus{outline:none;border-color:var(--blue-d)}
.quiz .chosen{font-size:13px;color:var(--espresso);background:#F6E9E6;border-radius:99px;padding:6px 14px;display:inline-block;margin:6px 0 4px}
.quiz .fine{font-size:11px;color:var(--muted)}.quiz .err{color:#8A3B2E;font-size:13px;min-height:18px}
.quiz .back{background:none;border:0;font:500 14px var(--sans);color:var(--espresso);cursor:pointer;text-decoration:underline}
.tg{display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-top:26px;text-align:left}
.tile{display:block;border:1px solid var(--line);border-radius:18px;overflow:hidden;background:#fff;cursor:pointer;padding:0;text-align:left;font:inherit;color:inherit}
.tile:hover{border-color:var(--blue);transform:translateY(-2px)}
.tile img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}
.tile b{display:block;font-weight:500;font-size:15px;padding:12px 14px 0}.tile span{display:block;font:italic 14px var(--serif);color:var(--gold);padding:2px 14px 14px}
.cats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:26px;text-align:left}
.cat{position:relative;border-radius:22px;overflow:hidden;min-height:300px;display:flex;align-items:flex-end;background:var(--blue) center/cover}
.cat::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(11,10,9,.7),rgba(11,10,9,0) 65%)}
.cat div{position:relative;z-index:1;color:#fff;padding:22px}.cat h3{font-size:22px;color:#fff}.cat p{color:#f1ece5;font-size:13px;margin-top:4px}
.steps h3{font-family:var(--serif);font-style:italic;font-weight:400;color:var(--gold)}
.why .photo{background-size:cover}
@media (max-width:1000px){.tg{grid-template-columns:repeat(3,1fr)}.cats{grid-template-columns:repeat(2,1fr)}.hd nav{gap:20px;font-size:14px}}
@media (max-width:820px){
 .tb>div,.hd>div{padding-left:16px;padding-right:16px}.tb>div{font-size:11.5px}
 .hd>div{height:66px}.hd nav,.hd .btn{display:none}.mb{display:flex}.hd .lg img{height:38px}
 h1{font-size:34px}h2{font-size:26px}
 .hc{min-height:480px;border-radius:22px}.hc .in{padding:26px}
 .ptop{grid-template-columns:1fr}.ptop .ttl{min-height:200px;padding:26px}.ptop .ttl h2{font-size:30px}.ptop .pick{padding:24px}
 .tg{grid-template-columns:repeat(2,1fr);gap:12px}.cats{grid-template-columns:1fr}.cat{min-height:220px}
 .quiz{padding:22px 18px}.quiz .fld{grid-template-columns:1fr}.quiz .row{flex-wrap:wrap}.quiz .row>div{flex:1 1 100%}.quiz .btn{flex:1}.quiz .stp{white-space:nowrap}
}

/* ===== Brand guide direction: tracked serif labels, cream and stone surfaces, soft shadows ===== */
.eyebrow,.ptop .ttl .eb,.hc .eb,.next .eb{font-family:"Cormorant Garamond",Georgia,serif;font-weight:600;text-transform:uppercase;letter-spacing:.24em;font-size:13px}
.hc .eb{font-size:14px;color:#F4F1EC}
.card,.panel,.quiz,.tile,.ptop .ttl{box-shadow:0 22px 44px -32px rgba(80,73,66,.32)}
.tile:hover{box-shadow:0 26px 50px -28px rgba(80,73,66,.4)}
.pick li::marker,.panel li::marker,.why li::marker{color:var(--champ)}
.safety{border:1px solid var(--nude)}
.panel.mint{background:#F0E9E0}
.sage{background:var(--sage)}
@media (max-width:820px){.hc .eb{letter-spacing:.14em;font-size:12px}}
'''

HEAD_FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&amp;family=Playfair+Display:ital,wght@0,400;1,400&amp;family=Cormorant+Garamond:wght@500;600&amp;display=swap" rel="stylesheet">'

def header(active=''):
    links = ''.join('<a%s href="%s%s" target="_top">%s</a>' % (' class="on"' if k == active else '', BASE, k, CATS[k]['label']) for k in ORDER)
    pricing = '<a href="#inquiry">Pricing</a>'
    mm = ''.join('<a href="%s%s" target="_top">%s</a>' % (BASE, k, CATS[k]['label']) for k in ORDER) + '<a href="#inquiry" data-close>Pricing</a>'
    return ('<div class="tb"><div><span>VIBEology Medspa | Prosper, TX</span><a href="tel:9725336293">Call or text 972-533-6293</a></div></div>'
            '<header class="hd"><div><a class="lg" href="%s" target="_top"><img src="img/wordmark.png" alt="VIBEology Medspa"></a>'
            '<nav>%s%s</nav><a class="btn" href="#inquiry">Book a Consultation</a>'
            '<button class="mb" type="button" aria-label="Open menu"><span></span></button></div></header>'
            '<div class="mm"><button class="x" type="button" aria-label="Close menu">&times;</button>%s<a class="btn" href="#inquiry" data-close>Book a Consultation</a></div>') % (SITE, links, pricing, mm)

def form_block(page_url, service='General'):
    tag = re.sub(r'src="[^"]*"', 'src="https://api.leadconnectorhq.com/widget/form/%s?service=%s&amp;page_url=%s&amp;source=wix-website"' %
                 (FORM_ID, service.replace(' ', '%20'), page_url), FORM_TAG, count=1)
    return ('<section class="center" id="inquiry"><h2>Request a Consultation</h2>'
            '<p>Tell us what you would like to improve and our team will follow up.</p>'
            '<div style="max-width:760px;margin:24px auto 0">%s<script src="https://link.msgsndr.com/js/form_embed.js"></script></div></section>' % tag)

def footer_blocks():
    return ('<section class="next"><div><h2>Visit us in Prosper</h2><p>VIBEology Medspa<br>4580 W University Dr #132, Prosper, TX 75078<br>Mon–Fri 7am–8pm · Sat 9am–6pm<br>Concierge mobile visits available<br><br>'
            '<a href="tel:9725336293" style="font-weight:600;color:#fff">Call or text 972-533-6293</a></p></div>'
            '<div><h3 style="font-size:18px;color:#fff">Sharon Suh, FNP-C</h3><p style="margin:4px 0 22px">Founder &amp; Nurse Practitioner</p>'
            '<a class="btn alt" href="#inquiry">Book a Consultation</a></div></section>')

COMMON_JS = r'''
(function(){
 var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
 var mm=$(".mm"),mb=$(".mb");
 if(mb){mb.onclick=function(){mm.classList.add("on")};$(".mm .x").onclick=function(){mm.classList.remove("on")};$$("[data-close]",mm).forEach(function(a){a.addEventListener("click",function(){mm.classList.remove("on")})})}
 /* store the wanted tab for the next page (sessionStorage survives the move between embeds) */
 document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[data-tab]");if(a){try{sessionStorage.setItem("vibe-tab",a.getAttribute("data-tab"))}catch(x){}}},true);
 /* GHL form: prefill from the quiz and carry the chosen treatment */
 var f=document.getElementById("inline-__FORM__");
 function setForm(k,v){if(!f||!f.src)return;try{var u=new URL(f.src);u.searchParams.set(k,v);f.src=u.toString()}catch(e){}}
 try{var d=JSON.parse(sessionStorage.getItem("vibe-quiz")||"null");if(d&&f){var u=new URL(f.src);u.searchParams.set("service",d.service);u.searchParams.set("timing",d.timing);u.searchParams.set("first_name",d.fn);u.searchParams.set("last_name",d.ln);u.searchParams.set("phone",d.ph);u.searchParams.set("email",d.em);f.src=u.toString()}}catch(e){}
 window.VIBE={setForm:setForm};
})();
'''.replace('__FORM__', FORM_ID)

# ---------------------------------------------------------------- category pages
def build_category(cat):
    c = CATS[cat]
    ov = extract(c['ov'], cat, overview=True)
    tabs = [('overview', 'Overview', ov)]
    for tid, label in c['tabs']:
        tabs.append((tid, label, extract(tid, cat)))
    # hero text: first paragraph of the overview intro
    first_p = ''
    m = re.search(r'<p[^>]*>(.*?)</p>', ov['intro'], re.S)
    if m:
        first_p = m.group(1)
    hero_title = html.escape(ov['name'])
    chips = ''.join('<button type="button" data-tab="%s"%s>%s</button>' % (tid, ' class="on"' if i == 0 else '', html.escape(l)) for i, (tid, l, _) in enumerate(tabs))
    panels = []
    for i, (tid, label, d) in enumerate(tabs):
        if tid == 'overview':
            top = ''
            if re.search(r'<li', ov['intro']):
                lis = re.search(r'<ul.*?</ul>', ov['intro'], re.S)
                top = '<div class="ptop"><div class="ttl"><div class="eb">%s</div><h2>%s</h2></div><div class="card pick">%s<a class="btn" href="#inquiry" data-svc="%s">Book a Consultation</a></div></div>' % (
                    html.escape(c['label']), 'About ' + html.escape(c['label']), (re.sub(r'^<p[^>]*>.*?</p>', '', ov['intro'], count=0, flags=re.S) if False else ov['intro']), html.escape(c['label']))
        else:
            top = '<div class="ptop"><div class="ttl"><div class="eb">%s</div><h2>%s</h2></div><div class="card pick">%s<a class="btn" href="#inquiry" data-svc="%s">Book Your Appointment</a></div></div>' % (
                html.escape(d['eyebrow'] or c['label']), html.escape(label), d['intro'], html.escape(label))
        safety = '<div class="safety"><b>Important Safety Information</b><p>%s</p></div>' % d['safety'] if d['safety'] else ''
        if d['safety'] and d['safety'].lstrip().startswith('<b>'):
            safety = '<div class="safety">%s</div>' % d['safety']
        panels.append('<div class="panel-x%s" id="p-%s" data-svc="%s">%s%s%s</div>' % (' on' if i == 0 else '', tid, html.escape(label if tid != 'overview' else c['label']), top, d['body'], safety))
    js = r'''
(function(){
 var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
 var chips=$$(".tabs button"),panels=$$(".panel-x"),CAT="__CAT__";
 function show(id,scroll){var ok=false;panels.forEach(function(p){var on=p.id==="p-"+id;if(on)ok=true});if(!ok)id="overview";
  panels.forEach(function(p){p.classList.toggle("on",p.id==="p-"+id)});chips.forEach(function(b){var on=b.getAttribute("data-tab")===id;b.classList.toggle("on",on);if(on&&scroll)b.scrollIntoView({block:"nearest",inline:"center"})});
  var p=document.getElementById("p-"+id);window.VIBE&&VIBE.setForm("service",p.getAttribute("data-svc")||"General");return id}
 chips.forEach(function(b){b.onclick=function(){show(b.getAttribute("data-tab"),true);var t=document.querySelector(".tabs");if(t&&t.getBoundingClientRect().top<0)t.scrollIntoView({behavior:"smooth"})}});
 document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[data-go]");if(a){e.preventDefault();show(a.getAttribute("data-go"),true);var t=document.querySelector(".tabs");t&&t.scrollIntoView({behavior:"smooth"})}
  var s=e.target.closest&&e.target.closest("a[data-svc]");if(s){window.VIBE&&VIBE.setForm("service",s.getAttribute("data-svc"))}});
 var want=(location.hash||"").slice(1),st=null;try{st=sessionStorage.getItem("vibe-tab");sessionStorage.removeItem("vibe-tab")}catch(e){}
 show(want||st||"overview",false);
})();'''.replace('__CAT__', cat)
    page_url = BASE + cat
    doc = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
           '<title>%s</title><meta name="description" content="%s"><link rel="icon" href="img/logo.png">%s<style>%s%s</style></head><body>'
           '%s<div class="wrap">'
           '<div class="hc" style="background-image:url(img/hero-%s.jpg)"><div class="in"><div class="eb">%s</div><h1>%s</h1><p>%s</p><a class="btn" href="#inquiry" data-svc="%s">Book a Consultation</a></div></div>'
           '<div class="tabs" role="tablist">%s</div>%s'
           '%s%s<div class="ft"><span>© VIBEology Medspa. Results vary. Treatments are performed by licensed providers after a consultation.</span><span>4580 W University Dr #132, Prosper, TX 75078</span></div></div>'
           '<script>%s</script><script>%s</script></body></html>') % (
        html.escape(ov['title']), html.escape(ov['desc'], quote=True), HEAD_FONTS, OLD_CSS, BRAND_CSS, header(cat), cat, html.escape(c['label']),
        hero_title, first_p, html.escape(c['label']), chips, ''.join(panels), form_block(page_url, c['label']), footer_blocks(), COMMON_JS, js)
    open(os.path.join(OUT, cat + '.html'), 'w', encoding='utf-8').write(doc)
    return len(doc), [(t[0], t[1]) for t in tabs]

# ---------------------------------------------------------------- home
def build_home():
    ov, _ = None, None
    tiles = ''.join('<button class="tile" type="button" data-i="%d"><img src="img/t-%s" alt="" loading="lazy"><b>%s</b><span>%s</span></button>' % (
        i, ph, html.escape(l), html.escape(tg)) for i, (l, tg, cat, tab, ph) in enumerate(SERVICES))
    cats_html = ''.join('<a class="cat" href="%s%s" target="_top" style="background-image:url(img/hero-%s.jpg)"><div><h3>%s</h3><p>%s</p></div></a>' % (
        BASE, k, k, CATS[k]['label'], d) for k, d in zip(ORDER, [
            'Soften expression lines with a plan built around your features.', 'Restore volume, contour and balance.',
            'SkinPen, peels, boosters and regenerative care for texture and glow.', 'Hormone therapy, weight loss and peptides for how you feel inside.']))
    data = json.dumps([[l, cat, tab, 't-' + ph] for (l, tg, cat, tab, ph) in SERVICES])
    intro_css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intro.css')).read() + '\n/* intro inside a tall Wix embed: keep the logo near the top of the iframe, cover the whole document */\nhtml.vi-on body{position:relative}\n.vi-intro{position:absolute;inset:0;place-items:initial}\nhtml.vi-on .vi-intro{display:block}\n.vi-stage{position:absolute;left:50%;top:min(50vh,430px);transform:translate(-50%,-50%)}\n.vi-intro.vi-out{transform:none}\n'
    intro_js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intro.js')).read()
    quiz_js = r'''
(function(){
 var S=__DATA__,BASE="__BASE__",$=function(s){return document.querySelector(s)};
 var body=$("#qz-body"),stp=$("#qz-stp"),bar=$("#qz-bar"),nx=$("#qz-next"),bk=$("#qz-back"),card=$("#quiz");
 var T=["This week","In the next 2 weeks","This month","Just researching"];
 var st={step:1,i:-1,timing:"",fn:"",ln:"",ph:"",em:""};
 function h(t){var d=document.createElement("div");d.textContent=t;return d.innerHTML}function q(v){return h(v).replace(/"/g,"&quot;")}
 function keep(){var g=function(i){var e=document.getElementById(i);return e?e.value:null};if(g("q-fn")!==null){st.fn=g("q-fn");st.ln=g("q-ln");st.ph=g("q-ph");st.em=g("q-em")}}
 function render(){var n=st.step;stp.textContent="Step "+n+": "+["Service","Timing","Your details"][n-1];bar.style.width=(n*33.3)+"%";nx.textContent=n==3?"Book My Consultation":"Next";bk.style.visibility=n>1?"visible":"hidden";
  if(n==1){body.innerHTML='<h3>What service are you interested in?</h3><div class="opts">'+S.map(function(s,i){return '<button type="button" class="opt'+(st.i==i?' sel':'')+'" data-i="'+i+'"><img src="img/'+s[3]+'" alt="">'+h(s[0])+'</button>'}).join("")+'</div>';nx.disabled=st.i<0;
   Array.prototype.forEach.call(body.querySelectorAll(".opt"),function(b){b.onclick=function(){st.i=+b.getAttribute("data-i");render()}})}
  else if(n==2){body.innerHTML='<h3>When would you like to come in?</h3><div class="chosen">Service: '+h(S[st.i][0])+'</div><div class="opts">'+T.map(function(t){return '<button type="button" class="opt'+(st.timing==t?' sel':'')+'" data-t="'+q(t)+'">'+h(t)+'</button>'}).join("")+'</div>';nx.disabled=!st.timing;
   Array.prototype.forEach.call(body.querySelectorAll(".opt"),function(b){b.onclick=function(){st.timing=b.getAttribute("data-t");render()}})}
  else{nx.disabled=false;body.innerHTML='<h3>Your details</h3><div class="chosen">'+h(S[st.i][0])+' · '+h(st.timing)+'</div><div class="fld"><input id="q-fn" placeholder="First name" autocomplete="given-name" value="'+q(st.fn)+'"><input id="q-ln" placeholder="Last name" autocomplete="family-name" value="'+q(st.ln)+'"><input class="full" id="q-ph" type="tel" placeholder="Phone" autocomplete="tel" value="'+q(st.ph)+'"><input class="full" id="q-em" type="email" placeholder="Email" autocomplete="email" value="'+q(st.em)+'"></div><p class="fine">By submitting, you agree to receive texts and emails from VIBEology Medspa about your consultation.</p><div class="err" id="q-err"></div>'}}
 function go(){var s=S[st.i];try{sessionStorage.setItem("vibe-tab",s[2])}catch(e){}var a=document.createElement("a");a.href=BASE+s[1];a.target="_top";document.body.appendChild(a);a.click()}
 function finish(){keep();var err=document.getElementById("q-err"),dg=(st.ph||"").replace(/\D/g,"");
  if(!st.fn.trim()||dg.length<10||!/^\S+@\S+\.\S+$/.test(st.em)){err.textContent="Please enter your first name, a 10-digit phone number and a valid email.";return}
  try{sessionStorage.setItem("vibe-quiz",JSON.stringify({service:S[st.i][0],timing:st.timing,fn:st.fn.trim(),ln:st.ln.trim(),ph:st.ph.trim(),em:st.em.trim()}));sessionStorage.setItem("vibe-quiz-done","1")}catch(e){}go()}
 nx.onclick=function(){if(st.step<3){st.step++;render()}else finish()};
 bk.onclick=function(){keep();st.step--;render()};
 Array.prototype.forEach.call(document.querySelectorAll(".tile"),function(t){t.onclick=function(){st.i=+t.getAttribute("data-i");st.step=2;st.timing="";render();card.scrollIntoView({behavior:"smooth",block:"start"})}});
 render();
})();'''.replace('__DATA__', data).replace('__BASE__', BASE)
    doc = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
           '<title>Med Spa in Prosper, TX | VIBEology Medspa</title>'
           '<meta name="description" content="VIBEology Medspa in Prosper, TX. Neurotoxin, dermal fillers, skin rejuvenation and wellness, guided by a provider who listens first. Book a consultation.">'
           '<link rel="icon" href="img/logo.png">%s<script>try{if(!sessionStorage.getItem("vibe-intro")&&!/[?&]nointro/.test(location.search))document.documentElement.classList.add("vi-on")}catch(e){}</script>'
           '<style>%s%s%s</style></head><body>'
           '<div class="vi-intro" id="viIntro" aria-hidden="true"><div class="vi-stage"><svg viewBox="0 0 100 100"><circle class="vi-ring" cx="50" cy="50" r="48"/><circle class="vi-ring2" cx="50" cy="50" r="43"/><g class="vi-orbit"><circle cx="50" cy="2" r="1.3"/></g></svg><img class="vi-logo" src="img/logo.png" alt="" width="660" height="700"></div></div>'
           '<div class="lh">%s<div class="wrap" id="top">'
           '<div class="hc" style="background-image:url(img/hero-home.jpg)"><div class="in"><div class="eb">VIBEology Medspa · Prosper, TX</div><h1>Refined Aesthetics. <em>Real Results.</em></h1><p>Personalized treatments for natural, radiant confidence.</p><a class="btn" href="#inquiry">Book Your Consultation</a></div></div>'
           '<div class="quiz" id="quiz"><div id="qz-body"></div><div class="row"><div style="display:flex;align-items:center;flex:1"><span class="stp" id="qz-stp"></span><span class="bar"><i id="qz-bar"></i></span></div>'
           '<button class="back" id="qz-back" type="button">Back</button><button class="btn" id="qz-next" type="button">Next</button></div></div>'
           '<section class="center"><h2>Browse by <em>Treatment</em></h2><p>Choose one and answer two quick questions to see your page.</p><div class="tg">%s</div></section>'
           '<section class="center"><h2>Treatments at <em>VIBEology</em></h2><p>Injectables, skin rejuvenation and wellness, guided by a provider who listens first.</p><div class="cats">%s</div></section>'
           '<section class="center"><h2>Your Path to a <em>Plan</em></h2><div class="steps"><div><h3>1. Book your Discovery Consultation</h3><p>Tell us what you would like to change and what you want to keep.</p></div><div><h3>2. Get your personal plan</h3><p>Your provider recommends treatments, timing and an estimate before you decide.</p></div><div><h3>3. Begin your treatment</h3><p>Start when you are ready, with follow-up care built into your plan.</p></div></div><a class="btn" href="#inquiry">Book a Consultation</a></section>'
           '<section class="why"><div class="card txt"><h2>Thoughtful Care.<br><em>Visible Results.</em></h2><p>Every plan starts with your goals, your features and the amount of change that feels right for you.</p><ul><li>Personalized plans built around you.</li><li>Natural-looking results.</li><li>Evidence-based care.</li><li>Aesthetics and wellness under one roof.</li><li>An inside-out approach to feeling beautiful.</li></ul><a class="btn" href="#inquiry">Book a Consultation</a></div>'
           '<div class="photo" style="background-image:url(img/sharon-suh.jpg)"><div class="badge"><b>Sharon Suh, FNP-C</b><span>Founder &amp; Nurse Practitioner</span></div></div></section>'
           '%s%s<div class="safety"><b>Important Information</b><p>Results vary. Treatments are performed by licensed providers after a consultation, and an estimate is given before you decide. Tell your provider about medications, medical conditions and pregnancy or breastfeeding before treatment.</p></div>'
           '<div class="ft"><span>© VIBEology Medspa</span><span>4580 W University Dr #132, Prosper, TX 75078</span></div></div></div>'
           '<script>%s</script><script>%s</script><script>%s</script></body></html>') % (
        HEAD_FONTS, OLD_CSS, BRAND_CSS, intro_css, header(''), tiles, cats_html, form_block(SITE, 'General'), footer_blocks(), COMMON_JS, quiz_js, intro_js)
    open(os.path.join(OUT, 'home.html'), 'w', encoding='utf-8').write(doc)
    return len(doc)

if __name__ == '__main__':
    info = {}
    for cat in ORDER:
        n, tabs = build_category(cat); info[cat] = tabs; print(cat, n // 1000, 'KB', len(tabs), 'tabs')
    print('home', build_home() // 1000, 'KB')
    json.dump(info, open(os.path.join(OUT, '..', 'tabs.json'), 'w'))
