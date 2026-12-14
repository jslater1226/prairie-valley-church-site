import re, base64, io
from PIL import Image

SRC='images/logo.png'
im=Image.open(SRC).convert('RGBA')

def data_uri(img):
    b=io.BytesIO(); img.save(b,'PNG',optimize=True)
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()

# square-pad then resize
w,h=im.size; s=max(w,h)
sq=Image.new('RGBA',(s,s),(0,0,0,0)); sq.paste(im,((s-w)//2,(s-h)//2))
logo=data_uri(sq.resize((136,136),Image.LANCZOS))
ic=Image.open('images/favicon-source.png').convert('RGBA')
fav=data_uri(ic.resize((64,64),Image.LANCZOS))
apple=data_uri(ic.resize((180,180),Image.LANCZOS))

# ---- SINGLE SOURCE OF TRUTH: edit here, rebuild ----
import grow
_G=grow.load()
_HAS_GROW=grow.has_content(_G)
import json, html as _h, urllib.parse as _u
_S=json.load(open('../data/site.json',encoding='utf-8'))
def _e(v): return _h.escape(str(v).strip(),quote=True).replace('\u2013','&ndash;')
_d=re.sub(r'\D','',_S['phone'])[-10:]
assert len(_d)==10, 'phone in data/site.json needs 10 digits'
CFG={
 'SUN_TIME':_e(_S['sunday_time']),
 'WED_TIME':_e(_S['wednesday_time']),
 'MON_TIME':_e(_S['monday_time']),
 'PHONE':_e(_S['phone']),
 'PHONE_TEL':'+1'+_d,
 'PHONE_LD':'+1-%s-%s-%s'%(_d[:3],_d[3:6],_d[6:]),
 'STREET':_e(_S['street']),
 'CITY':_e(_S['city']),
 'STATE':_e(_S['state']),
 'ZIP':_e(_S['zip']),
 'ADDR_LINE':_e('%s, %s, %s'%(_S['street'],_S['city'],_S['state'])),
 'MAP_QUERY':_u.quote_plus('%s %s %s %s'%(_S['street'],_S['city'],_S['state'],_S['zip'])),
 'LOGO_HEADER':logo,'FAV':fav,'APPLE':apple,
}

t=open('template_prev.html',encoding='utf-8').read()

# logo
t=re.sub(r'<!-- STAND-IN LOGO.*?</svg>','<img class="logo" src="{{LOGO_HEADER}}" alt="" width="52" height="52">',t,flags=re.S,count=1)
t=t.replace(".brand svg{width:48px;height:48px;flex:none;filter:drop-shadow(0 2px 8px rgba(0,0,0,.2));}",
 ".brand img{width:52px;height:52px;flex:none;display:block;filter:drop-shadow(0 2px 8px rgba(0,0,0,.25));}")
# menu bug: header must sit above the full-screen menu
t=t.replace("z-index:100;height:84px","z-index:200;height:84px")
t=t.replace("backdrop-filter:blur(10px);border-color","-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-color")
# tagline legibility
t=t.replace("font-size:.6rem;letter-spacing:.2em;font-family:var(--sans)","font-size:.66rem;letter-spacing:.12em;font-family:var(--sans)")
t=t.replace("  @media (max-width:960px){nav.links{display:none;}",
 "  @media (max-width:520px){.brand-word b{display:none;}.brand-word{font-size:1.25rem;}}\n  @media (max-width:960px){nav.links{display:none;}",1)
# head: favicon, theme color
t=t.replace('<meta name="description"','<meta name="theme-color" content="#02027D">\n<link rel="icon" type="image/png" href="{{FAV}}">\n<link rel="apple-touch-icon" href="{{APPLE}}">\n<meta name="description"',1)
# structured data: only what is verified
t=re.sub(r'<script type="application/ld\+json">.*?</script>','''<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Church","name":"Prairie Valley Church","telephone":"{{PHONE_LD}}","url":"@@DOM@@/","logo":"@@DOM@@/assets/logo.png","image":"@@DOM@@/assets/og.jpg","address":{"@type":"PostalAddress","streetAddress":"{{STREET}}","addressLocality":"{{CITY}}","addressRegion":"{{STATE}}","postalCode":"{{ZIP}}","addressCountry":"US"},"areaServed":[{"@type":"City","name":"Campbell"},{"@type":"City","name":"Lone Oak"},{"@type":"City","name":"Greenville"}],"sameAs":["https://www.facebook.com/pvbchurch.org","https://www.instagram.com/prairievalleychurch/","https://www.tiktok.com/@pvbchurch","https://www.youtube.com/@prairievalleybaptistchurch9414","https://pvbchurch.churchcenter.com"]}
</script>''',t,flags=re.S,count=1)
# dead-end groups button
t=re.sub(r'\s*<div style="margin-top:34px" class="reveal"><a class="btn" href="https://pvbchurch.churchcenter.com/groups".*?</div>','',t,flags=re.S,count=1)
# filler tile
t=t.replace("<div><b>Men's Prayer Meeting</b><span>Check the calendar for the current day and time</span></div>",
            "<div><b>Everything else</b><span>Special events and schedule changes are always on the full calendar</span></div>")
t=t.replace(">Church Center</a>",">Open Church Center</a>")
t=t.replace(' aria-live="polite"','')
t=t.replace('.hero-inner{position:relative;z-index:3;max-width:780px;}','.hero-inner{position:relative;z-index:3;width:100%;}.hero-inner>*{max-width:780px;}')
t=t.replace('.foot-bottom{border-top:1px solid rgba(255,255,255,.16);margin-top:38px;','.foot-bottom{border-top:0;position:relative;margin-top:38px;')
t=t.replace('</style>','.foot-bottom::before{content:"";position:absolute;left:24px;right:24px;top:0;border-top:1px solid rgba(255,255,255,.16);}\n@media (max-width:600px){.foot-bottom::before{left:20px;right:20px;}}\n</style>',1)
t=t.replace('up to 4th grade','through 5th grade')
exec(open('copyedit.txt').read())
# tokens (single source)
t=t.replace("2417+FM+513+Campbell+TX+75422","{{MAP_QUERY}}").replace("2417 FM 513<br>Campbell, TX 75422","{{STREET}}<br>{{CITY}}, {{STATE}} {{ZIP}}").replace("2417 FM 513, Campbell, TX 75422","{{ADDR_LINE}} {{ZIP}}").replace("2417 FM 513, Campbell, TX","{{ADDR_LINE}}").replace("2417 FM 513","{{STREET}}")
assert '2417' not in t, 'a hard-coded address is still in the page'
t=t.replace("10:45 AM","{{SUN_TIME}}").replace("6:00&ndash;7:30 PM","{{WED_TIME}}")
t=t.replace("6:00 PM","{{MON_TIME}}").replace("903.662.5275","{{PHONE}}").replace("+19036625275","{{PHONE_TEL}}")
t=t.replace('<!--MINROWS-->',_MINROWS)  # ministries are inserted after the site-wide replacements so what staff type is what shows
open('template.html','w',encoding='utf-8').write(t)

out=t
for k,v in CFG.items(): out=out.replace('{{'+k+'}}',v)
assert '{{' not in out, re.findall(r'\{\{.*?\}\}',out)
open('index.html','w',encoding='utf-8').write(out)
print('ok',len(out))

# ================= PRODUCTION BUILD (dist/) =================
import os, shutil, zipfile
DOM='https://pvbchurch.org'
NOINDEX=False  # launched on pvbchurch.org
if os.path.exists('dist'): shutil.rmtree('dist')
os.makedirs('dist/assets')
shutil.copytree('fonts','dist/assets/fonts')
def raw(u): return base64.b64decode(u.split(',',1)[1])
files={}
files[logo]='assets/logo.png'; files[fav]='assets/favicon-64.png'; files[apple]='apple-touch-icon.png'
files[H1]='assets/hero.jpg'; files[H2]='assets/worship.jpg'
prod=out
for uri,path in files.items():
    assert uri in prod,path
    open('dist/'+path,'wb').write(raw(uri)); prod=prod.replace(uri,path)
os.makedirs('dist/assets/people',exist_ok=True)
for _n,_b in _PIMGS.items(): open('dist/assets/people/'+_n,'wb').write(_b)
os.makedirs('dist/assets/site-photos',exist_ok=True)
for _n,_b in _SPHOTOS.items(): open('dist/assets/site-photos/'+_n,'wb').write(_b)
Image.open('images/favicon-source.png').convert('RGBA').save('dist/favicon.ico',sizes=[(16,16),(32,32),(48,48)])
# installable web app: icons + manifest
def _app_icon(size, frac):
    c=Image.new('RGBA',(size,size),(2,2,125,255)); d=int(size*frac)
    l=Image.open(SRC).convert('RGBA').resize((d,d),Image.LANCZOS); c.alpha_composite(l,((size-d)//2,(size-d)//2)); return c.convert('RGB')
os.makedirs('dist/assets/app',exist_ok=True)
_app_icon(192,.86).save('dist/assets/app/icon-192.png',optimize=True)
_app_icon(512,.86).save('dist/assets/app/icon-512.png',optimize=True)
_app_icon(512,.66).save('dist/assets/app/icon-maskable-512.png',optimize=True)
open('dist/manifest.webmanifest','w',encoding='utf-8').write(json.dumps({"name":"Prairie Valley Church","short_name":"Prairie Valley","description":"Prairie Valley Church in Campbell, Texas","start_url":"./","scope":"./","display":"standalone","background_color":"#02027D","theme_color":"#02027D","icons":[{"src":"assets/app/icon-192.png","sizes":"192x192","type":"image/png","purpose":"any"},{"src":"assets/app/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any"},{"src":"assets/app/icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},indent=1))
# social share image 1200x630: aerial photo + logo
ph=Image.open('images/hero-source.png').convert('RGB').crop((0,40,2000,1090)).resize((1200,630),Image.LANCZOS)
lg=Image.open(SRC).convert('RGBA'); lg=lg.resize((210,int(210*lg.size[1]/lg.size[0])),Image.LANCZOS)
ph=ph.convert('RGBA'); ph.alpha_composite(lg,(48,630-48-lg.size[1])); ph.convert('RGB').save('dist/assets/og.jpg','JPEG',quality=82,optimize=True)
head='<meta name="theme-color" content="#02027D">'
assert prod.count(head)==1
prod=prod.replace('@@DOM@@',DOM)
prod=prod.replace(head,head+'\n<link rel="canonical" href="%s/">\n<meta property="og:url" content="%s/">\n<meta property="og:site_name" content="Prairie Valley Church">\n<meta property="og:image" content="%s/assets/og.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="icon" href="favicon.ico" sizes="any">\n<link rel="manifest" href="manifest.webmanifest">\n<meta name="apple-mobile-web-app-title" content="Prairie Valley">\n<meta name="mobile-web-app-capable" content="yes">'%(DOM,DOM,DOM)+('\n<meta name="robots" content="noindex">' if NOINDEX else ''))
# ---- optional OneSignal push (does nothing until data/site.json has onesignal_app_id) ----
_OS=str(_S.get('onesignal_app_id') or '').strip()
if _OS:
    assert re.match(r'^[0-9a-fA-F-]{36}$',_OS), 'onesignal_app_id in data/site.json should look like xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx'
    _base=str(_S.get('onesignal_base_path') or '').strip().rstrip('/')
    assert _base=='' or re.match(r'^/[A-Za-z0-9._~/-]+$',_base), 'onesignal_base_path should be blank or start with / (for example /prairie-valley-church-site)'
    os.makedirs('dist/push/onesignal',exist_ok=True)
    open('dist/push/onesignal/OneSignalSDKWorker.js','w').write('importScripts("https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.sw.js");\n')
    _osh='<script src="https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js" defer></script>\n<script>window.OneSignalDeferred=window.OneSignalDeferred||[];OneSignalDeferred.push(async function(OneSignal){try{await OneSignal.init({appId:"%s",serviceWorkerPath:"%s/push/onesignal/OneSignalSDKWorker.js",serviceWorkerParam:{scope:"%s/push/onesignal/"}});}catch(e){window.__osFail=1;}});</script>'%(_OS,_base,_base)
    assert prod.count('</head>')==1
    prod=prod.replace('</head>',_osh+'\n</head>',1)
    _nf='''<div class="wrap notify" id="notify"><div><strong>Church notifications</strong><p id="notify-msg">Get announcements from Prairie Valley on your phone. You choose, and you can turn them off anytime.</p></div><button type="button" id="notify-btn">Turn on notifications</button></div>
<style>.notify{display:flex;justify-content:space-between;align-items:center;gap:18px;flex-wrap:wrap;border-top:1px solid rgba(255,255,255,.16);margin-top:30px;padding-top:22px;color:#fff;}.notify p{margin:4px 0 0;color:var(--navy-tint);max-width:56ch;}.notify button{font:inherit;font-weight:700;background:#fff;color:#02027D;border:0;border-radius:999px;padding:13px 26px;cursor:pointer;}.notify button[hidden]{display:none;}</style>
<div id="notify-bar" role="dialog" aria-label="Church notifications" hidden><p>Get church announcements on your phone?</p><div><button type="button" id="nb-yes">Turn on</button><button type="button" id="nb-no">Not now</button></div></div>
<style>#notify-bar{position:fixed;left:12px;right:12px;bottom:12px;z-index:145;background:#fff;color:#02027D;border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.35);padding:14px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;max-width:520px;margin:0 auto;}#notify-bar[hidden]{display:none;}#notify-bar p{margin:0;font-weight:700;}#notify-bar div{display:flex;gap:8px;}#notify-bar button{font:inherit;font-weight:700;border-radius:999px;padding:10px 18px;cursor:pointer;border:2px solid #02027D;}#nb-yes{background:#02027D;color:#fff;}#nb-no{background:#fff;color:#02027D;}@media (max-width:760px){#notify-bar{bottom:calc(72px + env(safe-area-inset-bottom));}}</style>
<script>(function(){var b=document.getElementById("notify-btn"),m=document.getElementById("notify-msg");if(!b)return;var ua=navigator.userAgent||"",ios=/iPad|iPhone|iPod/.test(ua)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1),sa=window.navigator.standalone===true||matchMedia("(display-mode: standalone)").matches||matchMedia("(display-mode: fullscreen)").matches;
if(ios&&!sa){b.hidden=true;m.textContent="On iPhone: tap the Share button in Safari, choose Add to Home Screen, then open the Prairie Valley icon from your home screen and come back to this button.";return;}
window.OneSignalDeferred=window.OneSignalDeferred||[];
OneSignalDeferred.push(function(OneSignal){try{if(OneSignal.Notifications.permission){m.textContent="Notifications are on. Thank you!";b.hidden=true;}}catch(e){}});
function enable(say){var done=false,tm=setTimeout(function(){if(!done)say("Notifications are not available on this page right now. Please try again in a moment, or open the site in Chrome.",1);},4000);
OneSignalDeferred.push(async function(OneSignal){done=true;clearTimeout(tm);if(window.__osFail){say("Notifications cannot be turned on from this web address. Please use pvbchurch.org.",1);return;}var t2=setTimeout(function(){say(sa?"Still waiting. Open your phone Settings, go to Apps, then Prairie Valley, then Notifications, and turn them on. Then come back here and tap again. If that does not work, open Chrome, visit this site, tap the lock icon by the address, and set Notifications to Allow.":"Still waiting for your browser. Look for a notifications prompt or a bell icon at the right end of the address bar and choose Allow. If you see neither, click the icon at the left of the address bar, open Site settings, set Notifications to Allow, then reload and tap again.",1);},8000);try{if(window.Notification&&Notification.permission==="denied"){clearTimeout(t2);say("Notifications are blocked for this site. Tap the lock icon by the address, open Notifications, and choose Allow.",1);return;}await OneSignal.Notifications.requestPermission();clearTimeout(t2);if(OneSignal.Notifications.permission){try{if(OneSignal.User.PushSubscription.optedIn===false)await OneSignal.User.PushSubscription.optIn();}catch(e){}say("Notifications are on. Thank you!",2);}else{say("Notifications are off. You can change this in your browser or phone settings.",1);}}catch(e){clearTimeout(t2);say("Sorry, something went wrong. Please try again later.",1);}});}
b.addEventListener("click",function(){m.textContent="One moment...";enable(function(t,s){m.textContent=t;if(s===2)b.hidden=true;});});
try{var bar=document.getElementById("notify-bar"),KEY="pvc_notify_dismissed",ok=sa&&window.Notification&&Notification.permission==="default";
if(ok){var t=parseInt(localStorage.getItem(KEY)||"0",10);if(t&&Date.now()-t<30*864e5)ok=false;}
if(ok){setTimeout(function(){bar.hidden=false;},6000);
document.getElementById("nb-no").addEventListener("click",function(){try{localStorage.setItem(KEY,String(Date.now()));}catch(e){}bar.hidden=true;});
document.getElementById("nb-yes").addEventListener("click",function(){var pp=bar.querySelector("p"),yy=document.getElementById("nb-yes"),nn=document.getElementById("nb-no");pp.textContent="One moment...";yy.hidden=true;enable(function(t,s){pp.textContent=t;m.textContent=t;nn.textContent="Close";if(s===2){b.hidden=true;setTimeout(function(){bar.hidden=true;},3500);}});});}}catch(e){}})();</script>
'''
    _fb='<div class="wrap foot-bottom">'
    assert prod.count(_fb)==1
    prod=prod.replace(_fb,_nf+_fb,1)
# ---- GoatCounter analytics (cookieless; dashboard at https://pvchurch.goatcounter.com) ----
# Added to the shared head, so the Grow page (derived from this page) inherits it. Link taps are counted as "events" via data-goatcounter-click.
assert prod.count('</head>')==1
prod=prod.replace('</head>','<script data-goatcounter="https://pvchurch.goatcounter.com/count"\n        async src="//gc.zgo.at/count.js"></script>\n</head>',1)
_GC=[('zeffy.com','give'),('youtube.com/@prairievalleybaptistchurch9414/streams','watch-live'),('open.spotify.com','listen-spotify'),
     ('google.com/maps','directions'),('churchcenter.com/calendar','calendar'),('churchcenter.com/pages/im-new','im-new'),
     ('facebook.com','social-facebook'),('instagram.com','social-instagram'),('tiktok.com','social-tiktok'),('youtube.com','social-youtube'),('tel:','call-church')]
def _gc_tag(m):
    tag=m.group(0); href=re.search(r'href="([^"]*)"',tag)
    if not href or 'data-goatcounter-click' in tag: return tag
    h=href.group(1); name=None
    s=re.search(r'churchcenter\.com/channels/\d+/series/(\d+)',h); f=re.search(r'churchcenter\.com/people/forms/(\d+)',h)
    if s: name='series-'+s.group(1)
    elif f: name='form-'+f.group(1)
    elif h.lower().endswith('.pdf'): name='newsletter-pdf'
    else:
        for k,v in _GC:
            if k in h: name=v; break
    return tag if not name else tag[:-1]+' data-goatcounter-click="click-%s">'%name
prod=re.sub(r'<a\s[^>]*href="[^"]*"[^>]*>',_gc_tag,prod)
# ---- install nudge (browser only; return visitors; Android/desktop use the install event, iPhone gets instructions) ----
_inst='''<div id="install-bar" role="dialog" aria-label="Install the Prairie Valley app" hidden><p id="ib-text">Install the Prairie Valley app for quick access?</p><div><button type="button" id="ib-yes">Install</button><button type="button" id="ib-no">Not now</button></div></div>
<style>#install-bar{position:fixed;left:12px;right:12px;bottom:12px;z-index:145;background:#fff;color:#02027D;border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.35);padding:14px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;max-width:520px;margin:0 auto;}#install-bar[hidden]{display:none;}#install-bar p{margin:0;font-weight:700;}#install-bar div{display:flex;gap:8px;}#install-bar button{font:inherit;font-weight:700;border-radius:999px;padding:10px 18px;cursor:pointer;border:2px solid #02027D;}#ib-yes{background:#02027D;color:#fff;}#ib-no{background:#fff;color:#02027D;}#install-bar button[hidden]{display:none;}@media (max-width:760px){#install-bar{bottom:calc(72px + env(safe-area-inset-bottom));}}</style>
<script>(function(){try{var sa=navigator.standalone===true||matchMedia("(display-mode: standalone)").matches||matchMedia("(display-mode: fullscreen)").matches;if(sa)return;
var bar=document.getElementById("install-bar"),txt=document.getElementById("ib-text"),yes=document.getElementById("ib-yes"),no=document.getElementById("ib-no"),KEY="pvc_install_dismissed",VK="pvc_visits",demo=/install-demo/.test(location.hash);
if(!demo&&sessionStorage.getItem(KEY))return;
var ua=navigator.userAgent||"",ios=/iPad|iPhone|iPod/.test(ua)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1),dp=null;
function show(){setTimeout(function(){bar.hidden=false;},6000);}
if(ios){txt.textContent="Add Prairie Valley to your home screen: tap the Share button, then Add to Home Screen.";yes.hidden=true;no.textContent="Got it";show();}
else{window.addEventListener("beforeinstallprompt",function(e){e.preventDefault();dp=e;show();});yes.addEventListener("click",function(){bar.hidden=true;if(dp){dp.prompt();dp=null;}});}
no.addEventListener("click",function(){try{sessionStorage.setItem(KEY,"1");}catch(e){}bar.hidden=true;});
window.addEventListener("appinstalled",function(){bar.hidden=true;});}catch(e){}})();</script>
'''
# --- Home page refresh (Dec 2026, Josh approved Dec 13 with TikTok polish fixes): real photo color, quieter chrome, brand's thin rule under titles ---
_REFRESH_CSS="""<style id="pvc-refresh">
.wide-photo::after,.photo-row figure .ph::after{display:none;}
.wide-photo img,.photo-row figure .ph img{filter:none;}
.hero-tint{background:linear-gradient(90deg,rgba(2,2,125,.95) 0%,rgba(2,2,125,.88) 36%,rgba(2,2,125,.42) 72%,rgba(2,2,125,.18) 100%);}
@media (max-width:760px){.hero-tint{background:linear-gradient(180deg,rgba(2,2,125,.9) 0%,rgba(2,2,125,.8) 100%);}}
.kicker::before{display:none;}
h2::after{width:100%;height:1px;border-radius:0;margin-top:18px;opacity:.9;}
.btn:hover{transform:none;box-shadow:none;}
.wk-step{background:var(--navy);border-left:0;border-radius:8px;color:var(--white);padding:24px 26px;}
.wk-step .kicker{color:var(--navy-tint);}
.wk-step p{color:var(--white);font-size:1.3rem;}
.q-feature{background:none;border-left:0;border-radius:0;padding:10px 0 28px;border-bottom:1px solid var(--navy);}
.q-feature p{font-size:clamp(1.6rem,3.4vw,2.5rem);line-height:1.3;font-style:italic;max-width:30ch;}
.q-card{border-radius:8px;}
.nl-latest{border-radius:8px;}
/* TikTok polish list (Dec 13) */
.btn{white-space:nowrap;}
.hero-tint{background:linear-gradient(90deg,rgba(2,2,125,.95) 0%,rgba(2,2,125,.94) 30%,rgba(2,2,125,.9) 40%,rgba(2,2,125,.83) 48%,rgba(2,2,125,.72) 55%,rgba(2,2,125,.58) 62%,rgba(2,2,125,.44) 69%,rgba(2,2,125,.32) 76%,rgba(2,2,125,.24) 84%,rgba(2,2,125,.19) 92%,rgba(2,2,125,.18) 100%);}
@media (max-width:760px){.hero-tint{background:linear-gradient(180deg,rgba(2,2,125,.9) 0%,rgba(2,2,125,.88) 30%,rgba(2,2,125,.84) 60%,rgba(2,2,125,.81) 85%,rgba(2,2,125,.8) 100%);}}
header.scrolled{box-shadow:0 4px 24px -12px rgba(2,2,125,.18);}
.brand img{filter:drop-shadow(0 2px 8px rgba(2,2,60,.3));}
.ev-img{box-shadow:0 6px 18px rgba(2,2,125,.14);}
#notify-bar,#install-bar{box-shadow:0 8px 30px rgba(2,2,90,.3);}
.q-feature blockquote p,.q-card blockquote p{text-indent:-.42em;}
</style>"""
assert prod.count('</head>')==1
prod=prod.replace('</head>',_REFRESH_CSS+'</head>',1)
prod=prod.replace(' <span class="arrow" aria-hidden="true">&rarr;</span>','').replace('<span class="arrow" aria-hidden="true">&rarr;</span>','')
assert prod.count('</body>')==1
prod=prod.replace('</body>',_inst+'</body>',1)
# Home page only: fetch the top photo first (it is a CSS background, so the browser finds it late). Grow pages don't use it.
_VP='<meta name="viewport" content="width=device-width,initial-scale=1">'
assert prod.count(_VP)==1
open('dist/index.html','w',encoding='utf-8').write(prod.replace(_VP,_VP+'\n<link rel="preload" as="image" href="assets/hero.jpg" fetchpriority="high">',1))
# --- Grow page refresh (Dec 2026, Frontend Design pass; Josh approved for /grow/ only, home page not yet) ---
# Real photo color, no dash before kickers, no arrows on links/buttons, thin navy rule under titles,
# solid navy "Your step this week", large unboxed featured quote.
_GROW_REFRESH_CSS="""<style id="pvc-refresh-grow">
.wide-photo::after,.photo-row figure .ph::after{display:none;}
.wide-photo img,.photo-row figure .ph img{filter:none;}
.hero-tint{background:linear-gradient(90deg,rgba(2,2,125,.95) 0%,rgba(2,2,125,.88) 36%,rgba(2,2,125,.42) 72%,rgba(2,2,125,.18) 100%);}
@media (max-width:760px){.hero-tint{background:linear-gradient(180deg,rgba(2,2,125,.9) 0%,rgba(2,2,125,.8) 100%);}}
.kicker::before{display:none;}
h2::after{width:100%;height:1px;border-radius:0;margin-top:18px;opacity:.9;}
.btn:hover{transform:none;box-shadow:none;}
.wk-step{background:var(--navy);border-left:0;border-radius:8px;color:var(--white);padding:24px 26px;}
.wk-step .kicker{color:var(--navy-tint);}
.wk-step p{color:var(--white);font-size:1.3rem;}
.q-feature{background:none;border-left:0;border-radius:0;padding:10px 0 28px;border-bottom:1px solid var(--navy);}
.q-feature p{font-size:clamp(1.6rem,3.4vw,2.5rem);line-height:1.3;font-style:italic;max-width:30ch;}
.q-card{border-radius:8px;}
.nl-latest{border-radius:8px;}
/* TikTok polish list (Dec 13) */
.btn{white-space:nowrap;}
.hero-tint{background:linear-gradient(90deg,rgba(2,2,125,.95) 0%,rgba(2,2,125,.94) 30%,rgba(2,2,125,.9) 40%,rgba(2,2,125,.83) 48%,rgba(2,2,125,.72) 55%,rgba(2,2,125,.58) 62%,rgba(2,2,125,.44) 69%,rgba(2,2,125,.32) 76%,rgba(2,2,125,.24) 84%,rgba(2,2,125,.19) 92%,rgba(2,2,125,.18) 100%);}
@media (max-width:760px){.hero-tint{background:linear-gradient(180deg,rgba(2,2,125,.9) 0%,rgba(2,2,125,.88) 30%,rgba(2,2,125,.84) 60%,rgba(2,2,125,.81) 85%,rgba(2,2,125,.8) 100%);}}
header.scrolled{box-shadow:0 4px 24px -12px rgba(2,2,125,.18);}
.brand img{filter:drop-shadow(0 2px 8px rgba(2,2,60,.3));}
.ev-img{box-shadow:0 6px 18px rgba(2,2,125,.14);}
#notify-bar,#install-bar{box-shadow:0 8px 30px rgba(2,2,90,.3);}
.q-feature blockquote p,.q-card blockquote p{text-indent:-.42em;}
</style>"""
def _grow_refresh(p):
    assert p.count('</head>')==1
    p=p.replace('</head>',_GROW_REFRESH_CSS+'</head>',1)
    return p.replace(' <span class="arrow" aria-hidden="true">&rarr;</span>','').replace('<span class="arrow" aria-hidden="true">&rarr;</span>','')
if _HAS_GROW:
    os.makedirs('dist/grow',exist_ok=True)
    open('dist/grow/index.html','w',encoding='utf-8').write(_grow_refresh(grow.page(prod,_G,DOM)))
    _PAST=grow.past_weeks(_G)
    for _w in _PAST:
        os.makedirs('dist/grow/%s'%grow.week_slug(_w),exist_ok=True)
        open('dist/grow/%s/index.html'%grow.week_slug(_w),'w',encoding='utf-8').write(_grow_refresh(grow.week_page(prod,_G,_w,DOM)))
    if _PAST:
        os.makedirs('dist/grow/weeks',exist_ok=True)
        open('dist/grow/weeks/index.html','w',encoding='utf-8').write(_grow_refresh(grow.weeks_page(prod,_G,DOM)))
_GROW_URLS=(['grow/']+['grow/%s/'%grow.week_slug(w) for w in grow.past_weeks(_G)]+(['grow/weeks/'] if grow.past_weeks(_G) else [])) if _HAS_GROW else []
open('dist/robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n'%DOM)
open('dist/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>%s/</loc><lastmod>2026-11-23</lastmod></url>%s</urlset>\n'%(DOM,''.join('<url><loc>%s/%s</loc></url>'%(DOM,u) for u in _GROW_URLS)))
open('dist/_headers','w').write('/assets/*\n  Cache-Control: public, max-age=86400\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
open('dist/404.html','w',encoding='utf-8').write('''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | Prairie Valley Church</title><meta name="robots" content="noindex"><link rel="icon" href="/assets/favicon-64.png"><style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#02027D;color:#fff;font-family:Calibri,Candara,Arial,sans-serif;text-align:center;padding:24px}img{width:84px;height:84px;margin-bottom:20px}h1{font-family:Georgia,serif;font-size:2.2rem;margin:0 0 12px}p{margin:0 0 28px;font-size:1.1rem;color:#C0C4EE}a{display:inline-block;background:#fff;color:#02027D;font-weight:700;padding:14px 30px;border-radius:999px;text-decoration:none}</style></head><body><main><img src="/assets/logo.png" alt=""><h1>We couldn't find that page</h1><p>It may have moved. Sundays at 10:45 AM, though, you'll find us right where we always are.</p><a href="/">Back to the home page</a></main></body></html>''')
_p='dist/404.html'; _404=open(_p,encoding='utf-8').read().replace('10:45 AM',CFG['SUN_TIME']); open(_p,'w',encoding='utf-8').write(_404)
# Short address printed as a QR code on the invite cards. Change TARGET to send scans somewhere else; printed cards keep working.
CARD_TARGET='/#visit'
os.makedirs('dist/card',exist_ok=True)
open('dist/card/index.html','w',encoding='utf-8').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Plan your visit | Prairie Valley Church</title><meta name="robots" content="noindex"><link rel="canonical" href="%s/"><meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%r)</script></head><body><p><a href="%s">Plan your visit to Prairie Valley Church</a></p></body></html>'%(DOM,CARD_TARGET,CARD_TARGET,CARD_TARGET))
with zipfile.ZipFile('prairie-valley-church-site.zip','w',zipfile.ZIP_DEFLATED) as z:
    for r,_,fs in os.walk('dist'):
        for f in fs:
            p=os.path.join(r,f); z.write(p,os.path.relpath(p,'dist'))
print('dist ok',os.path.getsize('dist/index.html'),os.path.getsize('prairie-valley-church-site.zip'))

# Publish: copy the finished site to the repo-root dist/ folder (this is what Netlify serves)
if os.path.exists('../dist'): shutil.rmtree('../dist')
shutil.copytree('dist','../dist')
print('copied to ../dist')
