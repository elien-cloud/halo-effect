#!/usr/bin/env python3
"""Build the Halo Philanthropy Flow PWA (index.html) from the design reference.

Reuses the EXACT inner markup of each .screen from the annotated source
(Light Deco .dc.html) for pixel fidelity, then transforms the storyboard into a
single-screen-at-a-time, fully-wired SPA per BUILD_SPEC.
"""
import re, html as _html

SRC = "/private/tmp/claude-501/-Users-elienbecque-code-elienima-com/7c5ac597-9143-42b4-866f-82435483a69f/scratchpad/handoff/design_handoff_philanthropy_flow/Philanthropy Flow - Light Deco.dc.html"
OUT = "/Users/elienbecque/code/halo-v2/index.html"

src = open(SRC, encoding="utf-8").read()

# screen id order (flow); index i -> id
IDS = ["01-home","02-start","03-benefit","04-set","05-about","06-give","07-gift",
       "08-tiers","09-howmany","10-allset","11-tracker","12-dashboard","13-wrapped"]

# split source into the 14 SCREEN comment blocks
blocks = re.split(r'<!--\s*─+\s*SCREEN \d+', src)[1:]  # [0]=preamble
assert len(blocks) >= 14, f"found {len(blocks)} blocks"

def inner_of(block):
    m = re.search(r'<div class="screen"([^>]*)>(.*)</div></div>\s*</div>', block, re.S)
    assert m, "screen inner not found"
    return m.group(1), m.group(2)

# ---------- transforms applied to each screen's inner HTML ----------
def common(h):
    h = h.replace('class="sb"', 'class="sb mock-statusbar"')
    # re-point optimized assets
    h = h.replace('assets/donor-thalita.png','assets/donor-thalita.jpg')
    h = h.replace('assets/donor-5.png','assets/donor-5.jpg')
    h = h.replace('assets/video-gift.png','assets/video-gift.jpg')
    # open-menu buttons
    h = h.replace('onClick="{{ openMenu }}"', 'data-action="open-menu"')
    # Back row -> actionable
    h = h.replace(
        '<span style="display:flex;align-items:center;gap:6px;font-family:var(--font-sans);font-size:15px;font-weight:500;color:var(--burg);"><i data-lucide="chevron-left" style="width:20px;height:20px;"></i>Back</span>',
        '<button class="tap" data-action="back" style="display:flex;align-items:center;gap:6px;font-family:var(--font-sans);font-size:15px;font-weight:500;color:var(--burg);"><i data-lucide="chevron-left" style="width:20px;height:20px;"></i>Back</button>')
    return h

# the Lux Solé wordmark -> recolorable PNG mask span
def wordmark(h, size_px, color_var):
    span = (f'<span class="wordmark" style="display:inline-block;width:{size_px*4.1:.0f}px;'
            f'max-width:78%;height:{size_px*1.18:.0f}px;background-color:{color_var};'
            f'-webkit-mask:url(assets/lux-wordmark.png) center/contain no-repeat;'
            f'mask:url(assets/lux-wordmark.png) center/contain no-repeat;" role="img" aria-label="Lux Solé"></span>')
    return span

sections = []
for i, idv in enumerate(IDS):
    style, h = inner_of(blocks[i])
    h = common(h)

    # primary CTA wiring
    nxt = IDS[i+1] if i+1 < len(IDS) else None
    if idv == "01-home":
        h = h.replace('<button class="tap ldcta">New philanthropic campaign</button>',
                      '<button class="tap ldcta" data-action="goto:02-start">New philanthropic campaign</button>')
        h = h.replace('<button class="tap" style="font-family:var(--font-sans);font-size:14px;color:var(--burg);text-align:center;width:100%;letter-spacing:.01em;">Start a broadcast</button>',
                      '<button class="tap" data-action="goto:11-tracker" style="font-family:var(--font-sans);font-size:14px;color:var(--burg);text-align:center;width:100%;letter-spacing:.01em;">Start a broadcast</button>')
        # wordmark (52px display in source)
        h = re.sub(r'<div style="font-family:\'Playground\',serif;[^"]*">Lux Solé</div>',
                   wordmark(h,52,'var(--burg)'), h)
    elif idv == "02-start":
        # make the X clickable -> home
        h = h.replace('<i data-lucide="x" style="width:22px;height:22px;color:var(--burg);"></i>',
                      '<button class="tap" data-action="goto:01-home" aria-label="Close" style="display:flex;color:var(--burg);"><i data-lucide="x" style="width:22px;height:22px;"></i></button>')

    # generic: wire the single primary .ldcta to next (screens 02-10).
    # Use a regex so it matches whether or not the button has extra attributes
    # (e.g. screen 03's Continue has style="margin-top:14px;").
    if idv in ("02-start","03-benefit","04-set","05-about","06-give","07-gift","08-tiers","09-howmany","10-allset"):
        h = re.sub(r'<button class="tap ldcta"', f'<button class="tap ldcta" data-action="goto:{nxt}"', h, count=1)

    # ----- selectable rows (tap to toggle a selected state) -----
    IND = '<span class="opt-ind"></span>'
    IND_T = '<span class="opt-ind" style="margin-top:3px;"></span>'
    if idv == "03-benefit":   # charities — single choice ("cause")
        h = h.replace('<div style="display:flex;flex-direction:column;gap:10px;">',
                      '<div data-group="cause" style="display:flex;flex-direction:column;gap:10px;">')
        h = h.replace('<div style="display:flex;align-items:center;gap:13px;padding:12px 14px;border:1px solid var(--line);border-radius:13px;background:#fff;">',
                      '<div class="selrow" data-action="select" style="display:flex;align-items:center;gap:13px;padding:12px 14px;border:1px solid var(--line);border-radius:13px;background:#fff;">')
        h = h.replace('<span style="width:26px;height:26px;border-radius:50%;background:var(--violet-l);display:flex;align-items:center;justify-content:center;flex:none;"><i data-lucide="plus" style="width:16px;height:16px;color:var(--violet);"></i></span>', IND)
    elif idv == "05-about":   # connected accounts — multi toggle, pre-on
        h = h.replace('<div style="display:flex;align-items:center;gap:14px;padding:14px 2px;border-top:1px solid var(--line);">',
                      '<div class="selrow is-sel" data-action="select" style="display:flex;align-items:center;gap:14px;padding:14px 2px;border-top:1px solid var(--line);">')
        h = h.replace('<i data-lucide="check" style="width:17px;height:17px;color:var(--burg);flex:none;"></i>', IND)
    elif idv == "06-give":    # gift options — single choice ("gift"), first preselected
        h = h.replace('<div style="display:flex;flex-direction:column;margin-top:24px;">',
                      '<div data-group="gift" style="display:flex;flex-direction:column;margin-top:24px;">')
        h = h.replace('<div style="display:flex;align-items:flex-start;gap:15px;padding:17px 2px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);">',
                      '<div class="selrow" data-action="select" style="display:flex;align-items:flex-start;gap:15px;padding:17px 2px;border-top:1px solid var(--line);border-bottom:1px solid var(--line);">')
        h = h.replace('<div style="display:flex;align-items:flex-start;gap:15px;padding:17px 2px;border-top:1px solid var(--line);">',
                      '<div class="selrow" data-action="select" style="display:flex;align-items:flex-start;gap:15px;padding:17px 2px;border-top:1px solid var(--line);">')
        h = h.replace('<div class="selrow" data-action="select"', '<div class="selrow is-sel" data-action="select"', 1)
        h = h.replace('<span style="width:23px;height:23px;border-radius:50%;background:var(--burg);display:flex;align-items:center;justify-content:center;flex:none;margin-top:3px;"><i data-lucide="check" style="width:14px;height:14px;color:#fff;"></i></span>', IND_T)
        h = h.replace('<span style="width:23px;height:23px;border-radius:50%;border:1.5px solid var(--line);flex:none;margin-top:3px;"></span>', IND_T)
    elif idv == "08-tiers":   # giving tiers — single choice ("tier"), first preselected
        h = h.replace('<div style="display:flex;flex-direction:column;gap:11px;margin-top:20px;">',
                      '<div data-group="tier" style="display:flex;flex-direction:column;gap:11px;margin-top:20px;">')
        h = h.replace('<div style="display:flex;align-items:center;gap:12px;border:1px solid var(--line);border-radius:14px;padding:15px 16px;background:#fff;">',
                      '<div class="selrow tier" data-action="select" style="display:flex;align-items:center;gap:12px;border:1px solid var(--line);border-radius:14px;padding:15px 16px;background:#fff;">')
        h = h.replace('<div class="selrow tier" data-action="select"', '<div class="selrow tier is-sel" data-action="select"', 1)

    # stepper buttons (09)
    if idv == "09-howmany":
        h = h.replace('<span style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;flex:none;"><i data-lucide="minus" style="width:22px;height:22px;color:var(--burg-l);"></i></span>',
                      '<button class="tap" data-action="step:-1" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;flex:none;color:var(--burg-l);"><i data-lucide="minus" style="width:22px;height:22px;"></i></button>')
        h = h.replace('<span style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;flex:none;"><i data-lucide="plus" style="width:22px;height:22px;color:var(--burg-l);"></i></span>',
                      '<button class="tap" data-action="step:1" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;flex:none;color:var(--burg-l);"><i data-lucide="plus" style="width:22px;height:22px;"></i></button>')
        h = h.replace('letter-spacing:-.01em;min-width:88px;text-align:center;">100</span>',
                      'letter-spacing:-.01em;min-width:88px;text-align:center;" id="qty">100</span>')
        h = h.replace('letter-spacing:-.025em;margin-top:12px;">$85k–$300k</div>',
                      'letter-spacing:-.025em;margin-top:12px;" id="raise">$85k–$300k</div>')

    st = f' style="{style.strip()}"' if 'background' in style else ''
    sections.append(f'<section class="screen" data-screen="{idv}"><div class="artboard"{st}>\n{h}\n</div></section>')

# ---------- menu drawer (overlay) from SCREEN 14 ----------
menu_block = blocks[13]
m = re.search(r'(<div style="position:absolute;top:0;bottom:0;right:0;width:250px;.*?</div>\s*</div>)\s*</div></div>', menu_block, re.S)
drawer = m.group(1)
drawer = drawer.replace('onClick="{{ closeMenu }}"', 'data-action="close-menu"')
drawer = drawer.replace('onClick="{{ goPage }}"', 'data-action="goto:10-allset"')
drawer = drawer.replace('onClick="{{ goTracker }}"', 'data-action="goto:11-tracker"')
drawer = drawer.replace('onClick="{{ goDashboard }}"', 'data-action="goto:12-dashboard"')
drawer = drawer.replace('onClick="{{ goWrapped }}"', 'data-action="goto:13-wrapped"')
# neutralize the source's hardcoded "Dashboard active" styling so only the
# real current screen highlights (handled dynamically in app.js)
drawer = drawer.replace('font-size:15px;color:#0F7A43;font-weight:600;border-bottom',
                        'font-size:15px;color:var(--text-body);border-bottom')
drawer = drawer.replace('<i data-lucide="layout-grid" style="width:19px;height:19px;color:#0F7A43;"></i>',
                        '<i data-lucide="layout-grid" style="width:19px;height:19px;color:var(--burg-l);"></i>')
# screen-preview rows: pickScreen + data-idx -> goto id (idx 0..12; 13=menu has no screen -> drop action)
def pick_repl(mt):
    idx = int(mt.group(1))
    if idx < len(IDS):
        return f'data-action="goto:{IDS[idx]}" data-idx="{idx}"'
    return f'data-idx="{idx}"'  # "14 Menu" preview -> inert
drawer = re.sub(r'onClick="\{\{ pickScreen \}\}" data-idx="(\d+)"', pick_repl, drawer)
# wordmark in drawer header (33px)
drawer = re.sub(r'<span style="font-family:\'Playground\',serif;[^"]*">Lux Solé</span>',
                wordmark(drawer,33,'var(--burg-d)'), drawer)
drawer = drawer.replace('assets/lux-hero.jpg','assets/lux-hero.jpg')  # noop, kept local

menu_overlay = f'''<div id="menu" class="menu-overlay" hidden>
  <div class="menu-scrim" data-action="close-menu"></div>
  {drawer}
</div>'''

SCREENS_HTML = "\n\n".join(sections)

# ---------- assemble index.html ----------
HEAD_CSS = r"""
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent;}
html,body{height:100%;}
body{
  background:#C2CAD3;
  font-family:'Josefin Sans',sans-serif;
  overscroll-behavior:none;
  -webkit-user-select:none;user-select:none;
}
.phi{
  --violet:#6F95BD;--violet-d:#587EA6;--violet-l:#E7EEF5;
  --burg:#525C6A;--burg-d:#3F4756;--burg-l:#8893A1;
  --pink:#F3F5F8;--pink-2:#E2E9F0;--paper:#FBFAFB;
  --brand:#6F95BD;--on-brand:#FFFFFF;
  --text-strong:#525C6A;--text-body:#5A6470;--text-muted:#9AA3AD;--line:#E4E9EF;
  --gold:#C8A6B4;--gold-l:#E7D3DB;--gold-d:#A98796;
  --ease-out:cubic-bezier(.22,.61,.36,1);
  --font-sans:'Josefin Sans',sans-serif;--font-serif:'Poiret One',sans-serif;--font-display:'Poiret One',sans-serif;
}
/* The design is a fixed 336x728 artboard. We scale the WHOLE artboard to the
   device (transform:scale), so type + spacing grow together and the composition
   the designer made is preserved — just bigger, filling a real phone. */
.app{position:fixed;inset:0;overflow:hidden;background:linear-gradient(180deg,#FBF8F8 0%,#F3F5F8 100%);}
.stage{position:absolute;left:0;right:0;top:env(safe-area-inset-top,0px);bottom:env(safe-area-inset-bottom,0px);display:flex;align-items:center;justify-content:center;overflow:hidden;}
.screen{position:absolute;inset:0;display:none;align-items:center;justify-content:center;}
.screen.active{display:flex;}
.artboard{width:336px;height:728px;flex:none;position:relative;display:flex;flex-direction:column;overflow:hidden;background:linear-gradient(180deg,#FBF8F8 0%,#F3F5F8 100%);transform:scale(var(--s,1));transform-origin:center center;}
.sb{display:flex;justify-content:space-between;align-items:center;padding:15px 28px 7px;font-family:var(--font-sans);font-size:13px;font-weight:400;color:var(--burg);flex:none;}
/* installed: real iOS status bar shows; keep the mock bar's space (no shift) */
@media (display-mode:standalone),(display-mode:fullscreen){
  .mock-statusbar{visibility:hidden;}
}
.tap{cursor:pointer;border:none;background:none;font:inherit;color:inherit;text-align:left;}
.tap:active{opacity:.6;}
.ldcta{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;background:linear-gradient(100deg,#F0CDD9 0%,#DEE2E9 48%,#BCD3E8 100%);color:#48515F;font-family:'Josefin Sans',sans-serif;font-weight:600;font-size:15px;line-height:1;letter-spacing:.04em;text-align:center;padding:17px 16px;border-radius:999px;box-shadow:0 8px 20px rgba(150,170,190,.45),inset 0 1px 0 rgba(255,255,255,.6);transition:transform .12s;}
.ldcta:active{transform:scale(.98);}
.swatch{width:26px;height:26px;border-radius:7px;}
/* selectable rows */
.selrow{cursor:pointer;transition:transform .12s,border-color .15s,background .15s;}
.selrow:active{transform:scale(.99);}
.opt-ind{width:23px;height:23px;border-radius:50%;border:1.5px solid var(--line);background:#fff;position:relative;flex:none;transition:background .15s,border-color .15s;}
.opt-ind::after{content:"";position:absolute;left:7.5px;top:4px;width:5px;height:9px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg);opacity:0;transition:opacity .12s;}
.is-sel .opt-ind{background:var(--burg);border-color:var(--burg);}
.is-sel .opt-ind::after{opacity:1;}
/* giving tiers: whole card highlights */
.tier.is-sel{border-color:var(--violet)!important;background:var(--violet-l)!important;box-shadow:0 0 0 1px var(--violet);}
/* menu overlay */
.menu-overlay{position:absolute;inset:0;z-index:50;}
.menu-overlay[hidden]{display:none;}
.menu-scrim{position:absolute;inset:0;background:rgba(60,71,86,.34);animation:fade .2s ease;}
.menu-overlay .drawer-anim{animation:slidein .26s var(--ease-out);}
@keyframes fade{from{opacity:0;}to{opacity:1;}}
@keyframes slidein{from{transform:translateX(100%);}to{transform:translateX(0);}}
.menu-overlay [data-action]{cursor:pointer;}
.menu-item-active{color:#0F7A43!important;font-weight:600;}
@keyframes phi-pop{0%{transform:scale(.4);opacity:0;}60%{transform:scale(1.1);opacity:1;}100%{transform:scale(1);opacity:1;}}
@keyframes phi-ring{0%{transform:scale(.6);opacity:.55;}100%{transform:scale(1.9);opacity:0;}}
@keyframes phi-spark{0%{transform:translateY(6px) scale(.4);opacity:0;}40%{opacity:1;}100%{transform:translateY(-22px) scale(1);opacity:0;}}
@keyframes phi-live{0%{box-shadow:0 0 0 0 rgba(22,163,74,.55);}70%{box-shadow:0 0 0 9px rgba(22,163,74,0);}100%{box-shadow:0 0 0 0 rgba(22,163,74,0);}}
@keyframes phi-draw{from{stroke-dashoffset:760;}to{stroke-dashoffset:0;}}
@keyframes phi-dot{0%{opacity:0;transform:scale(0);}70%{opacity:0;transform:scale(0);}100%{opacity:1;transform:scale(1);}}
.dstar{position:absolute;background:radial-gradient(circle,#FFFDF5 0%,var(--gold-l) 50%,var(--gold) 100%);clip-path:polygon(50% 0%,55% 45%,100% 50%,55% 55%,50% 100%,45% 55%,0% 50%,45% 45%);animation:phi-spark 3.8s ease-out infinite;}
"""

doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, maximum-scale=1, user-scalable=no">
<title>Halo · Philanthropy</title>
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#FBFAFB">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="Halo">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="stylesheet" href="fonts.css">
<style>{HEAD_CSS}</style>
</head>
<body>
<div class="phi app" id="app">
<div class="stage">
{SCREENS_HTML}
</div>
{menu_overlay}
</div>
<script src="lucide.min.js"></script>
<script src="app.js"></script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(doc)
print("wrote", OUT, len(doc), "bytes;", len(sections), "screens")
print("screens:", [s.split('data-screen=\"')[1][:12] for s in sections])

# ---------- service worker (offline + auto-update) ----------
import hashlib, os, json
proj = os.path.dirname(OUT)
SKIP = {"sw.js", "build.py", "README.md", ".nojekyll", ".DS_Store"}
cache_files = ["./"]
for root, dirs, files in os.walk(proj):
    dirs[:] = [d for d in dirs if d not in (".git",)]
    for f in files:
        rel = os.path.relpath(os.path.join(root, f), proj)
        if rel in SKIP or rel.endswith(".py") or rel.startswith(".git"):
            continue
        cache_files.append(rel)
cache_files = sorted(set(cache_files))
# version hash: changes only when content actually changes -> SW updates then
hh = hashlib.sha1()
for f in ("index.html", "app.js", "manifest.webmanifest"):
    hh.update(open(os.path.join(proj, f), "rb").read())
for f in cache_files:
    hh.update(f.encode())
VER = hh.hexdigest()[:10]
SW = ("const VERSION='" + VER + "';\n"
      "const CACHE='halo-'+VERSION;\n"
      "const ASSETS=" + json.dumps(cache_files) + ";\n"
      "self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).catch(()=>{}));});\n"
      "self.addEventListener('activate',e=>{e.waitUntil((async()=>{const ks=await caches.keys();await Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)));await self.clients.claim();})());});\n"
      "self.addEventListener('fetch',e=>{const req=e.request;if(req.method!=='GET')return;\n"
      "if(req.mode==='navigate'){e.respondWith(fetch(req).then(r=>{const cp=r.clone();caches.open(CACHE).then(c=>c.put(req,cp));return r;}).catch(()=>caches.match(req).then(m=>m||caches.match('index.html'))));return;}\n"
      "e.respondWith(caches.match(req).then(m=>m||fetch(req).then(r=>{const cp=r.clone();caches.open(CACHE).then(c=>c.put(req,cp));return r;})));});\n")
open(os.path.join(proj, "sw.js"), "w").write(SW)
print("sw.js version", VER, "caching", len(cache_files), "files")
