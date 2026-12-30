#!/usr/bin/env python3
"""Build frlq.co — multi-page static site aligned with the 2026 Froliq story.

Outputs:
  docs/        — index/work/apps/services/team/news/about/contact.html,
                 project-*.html, team-*.html, news-*.html detail pages,
                 404.html, sitemap.xml, robots.txt, assets/
  preview.html — single-file version with hash routing + data-URI images

Brand: Froliq logo purple #9b02ff -> blue #20bdff.
Type:  Bricolage Grotesque (display) / Instrument Sans (body) / IBM Plex Mono (labels).
"""
import base64, json, mimetypes, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, 'assets')
OUT = os.path.join(ROOT, 'docs')

# Custom domain served by GitHub Pages (DNS at GoDaddy points here since 2026-11-08).
CUSTOM_DOMAIN = "frlq.co"
SITE_URL = f"https://{CUSTOM_DOMAIN}"

LOGO_SVG = open(os.path.join(ASSETS, 'froliq-logo.svg')).read()
LOGO_SVG = LOGO_SVG.replace('id="Layer_1-534353042"', 'class="logo-mark" aria-hidden="true"')

# Every "Request a demo" / membership button opens the contact form, which Web3Forms delivers
# to the shared inbox. The access key is public by design (it only allows sending to that inbox).
FORM_EMAIL = "immersivetech@frlq.co"
FORM_ENDPOINT = "https://api.web3forms.com/submit"
WEB3FORMS_KEY = "77514cad-8596-489d-8599-0f33d1cc8b3d"

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Instrument+Sans:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap">'

CSS = r"""
:root{
  --ground:#f7f5fc; --card:#ffffff; --card-2:#f1ecfa;
  --ink:#191036; --body:#4a4066; --muted:#8b81a6; --line:#e5dff2;
  --purple:#9b02ff; --blue:#20bdff;
  --purple-soft:#f2e4ff; --blue-soft:#e0f6ff;
  --grad:linear-gradient(115deg,#9b02ff 10%,#20bdff 90%);
  --shadow:0 14px 40px rgba(45,20,90,.10);
  --nav-bg:rgba(247,245,252,.82);
  --chip-bg:transparent;
  --cta-bg:#191036; --cta-ink:#ffffff; --cta-sub:#cfc5ea; --cta-line:transparent;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --ground:#0f0a1e; --card:#191131; --card-2:#211846;
    --ink:#f3eeff; --body:#c9c0e2; --muted:#8d82ab; --line:#2c2350;
    --purple:#bb5cff; --blue:#4fcbff;
    --purple-soft:#2c1a4d; --blue-soft:#122c44;
    --grad:linear-gradient(115deg,#bb5cff 10%,#4fcbff 90%);
    --shadow:0 14px 40px rgba(0,0,0,.45);
    --nav-bg:rgba(15,10,30,.82);
    --chip-bg:#f3eeff;
    --cta-bg:#191131; --cta-ink:#f3eeff; --cta-sub:#c9c0e2; --cta-line:#2c2350;
  }
}
:root[data-theme="dark"]{
  --ground:#0f0a1e; --card:#191131; --card-2:#211846;
  --ink:#f3eeff; --body:#c9c0e2; --muted:#8d82ab; --line:#2c2350;
  --purple:#bb5cff; --blue:#4fcbff;
  --purple-soft:#2c1a4d; --blue-soft:#122c44;
  --grad:linear-gradient(115deg,#bb5cff 10%,#4fcbff 90%);
  --shadow:0 14px 40px rgba(0,0,0,.45);
  --nav-bg:rgba(15,10,30,.82);
  --chip-bg:#f3eeff;
  --cta-bg:#191131; --cta-ink:#f3eeff; --cta-sub:#c9c0e2; --cta-line:#2c2350;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
  margin:0;background:var(--ground);color:var(--body);
  font-family:"Instrument Sans",-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;
  font-size:17px;line-height:1.65;
}
h1,h2,h3{font-family:"Bricolage Grotesque","Instrument Sans",Helvetica,sans-serif;color:var(--ink);letter-spacing:-.015em;line-height:1.12;text-wrap:balance;margin:0 0 14px}
h1{font-size:clamp(38px,5.6vw,62px);font-weight:800}
h2{font-size:clamp(28px,3.6vw,40px);font-weight:800}
h3{font-size:20px;font-weight:700}
p{margin:0 0 14px}
a{color:var(--ink)}
img{max-width:100%;display:block}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px}
.mono{font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace}
.eyebrow{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:12.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--purple);margin:0 0 14px}
.grad-text{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
section{padding:64px 0}
.sec-head{max-width:640px;margin-bottom:40px}
.sec-head p{color:var(--body)}
.sec-foot{margin-top:28px}
.arrow-lnk{font-weight:600;text-decoration:none;color:var(--purple)}
.arrow-lnk:hover{text-decoration:underline}

/* nav */
.nav{position:sticky;top:0;z-index:50;background:var(--nav-bg);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.nav-in{display:flex;align-items:center;gap:22px;height:66px}
.brand{display:flex;align-items:center;text-decoration:none;margin-right:auto}
.brand svg{height:38px;width:auto}
.nav a.lnk{text-decoration:none;color:var(--body);font-weight:500;font-size:15px;padding:4px 2px;border-bottom:2px solid transparent}
.nav a.lnk:hover{color:var(--ink)}
.nav a.lnk.on{color:var(--ink);border-bottom-color:var(--purple)}
.btn{display:inline-block;padding:12px 22px;border-radius:999px;font-weight:600;font-size:15.5px;text-decoration:none;transition:transform .15s ease,box-shadow .15s ease}
.btn:active{transform:scale(.98)}
.btn-grad{background:var(--grad);color:#fff;box-shadow:0 6px 20px rgba(155,2,255,.28)}
.btn-grad:hover{transform:translateY(-1px);box-shadow:0 10px 26px rgba(155,2,255,.36)}
.btn-ghost{border:1.5px solid var(--line);color:var(--ink);background:var(--card)}
.btn-ghost:hover{border-color:var(--purple)}
.nav .btn{padding:9px 18px}
@media(max-width:980px){.nav a.lnk{display:none}.nav-mob{display:flex !important}}
.nav-mob{display:none;gap:16px;overflow-x:auto;padding:10px 24px;border-top:1px solid var(--line)}
.nav-mob a{text-decoration:none;color:var(--body);font-weight:500;font-size:14px;white-space:nowrap}

/* page head (subpages) */
.page-head{padding:64px 0 8px}
.page-head p.sub{font-size:18.5px;max-width:620px;color:var(--body)}

/* hero (home) */
.hero{position:relative;padding:80px 0 64px;overflow:hidden}
.hero::before{content:"";position:absolute;inset:0;z-index:0;
  background-image:radial-gradient(var(--line) 1.2px, transparent 1.2px);
  background-size:26px 26px;
  -webkit-mask-image:radial-gradient(720px 460px at 74% 10%,#000 0%,transparent 72%);
  mask-image:radial-gradient(720px 460px at 74% 10%,#000 0%,transparent 72%);
}
.hero-grid{position:relative;z-index:1;display:grid;grid-template-columns:1.05fr .95fr;gap:44px;align-items:center}
.hero .lede{font-size:19.5px;max-width:620px;color:var(--body)}
.hero-cta{display:flex;gap:14px;flex-wrap:wrap;margin:30px 0 0}
.hero-video{position:relative;border-radius:22px;overflow:hidden;border:5px solid var(--card);box-shadow:0 18px 50px rgba(25,16,54,.22);transform:rotate(1.2deg);aspect-ratio:16/9;background:#0f0a1e}
.hero-video video{width:100%;height:100%;object-fit:cover;display:block}
.hero-video .reel-tag{position:absolute;left:14px;bottom:12px;font-family:"IBM Plex Mono",monospace;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:#fff;background:rgba(15,10,30,.62);padding:5px 11px;border-radius:999px;backdrop-filter:blur(6px)}
@media(max-width:900px){
  .hero-grid{grid-template-columns:1fr}
  .hero-video{margin-top:8px;transform:none}
}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:56px;position:relative;z-index:1}
.stat{border-top:2.5px solid transparent;border-image:var(--grad) 1;padding-top:16px}
.stat b{display:block;font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:32px;color:var(--ink);font-variant-numeric:tabular-nums}
.stat span{font-size:13.5px;color:var(--muted)}
@media(max-width:860px){.stats{grid-template-columns:repeat(2,1fr)}}

/* client logo strip */
.clients{padding:34px 0 42px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.clients .label{text-align:center;font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin-bottom:20px}
.logo-row{display:flex;flex-wrap:wrap;justify-content:center;gap:14px 26px;align-items:center}
.logo-chip{background:var(--chip-bg);border-radius:14px;padding:10px 16px;display:flex;align-items:center;justify-content:center}
.logo-chip img{height:38px;width:auto;max-width:170px;object-fit:contain;filter:grayscale(1);opacity:.72;transition:filter .2s ease,opacity .2s ease}
.logo-chip:hover img{filter:none;opacity:1}

/* library filters */
.filters{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 28px}
.fchip{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:13px;padding:8px 16px;border-radius:999px;border:1.5px solid var(--line);background:var(--card);color:var(--body);cursor:pointer;transition:border-color .15s ease}
.fchip:hover{border-color:var(--purple)}
.fchip.on{background:var(--grad);color:#fff;border-color:transparent}
.lib-grid .app[hidden]{display:none}

/* contact form */
.cform{max-width:760px;display:flex;flex-direction:column;gap:16px;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:28px 26px}
.cform .row2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.cform label{display:flex;flex-direction:column;gap:6px;font-weight:600;font-size:14.5px;color:var(--ink)}
.cform input,.cform select,.cform textarea{font:inherit;font-weight:400;font-size:15.5px;padding:11px 14px;border-radius:12px;border:1.5px solid var(--line);background:var(--ground);color:var(--ink);width:100%;box-sizing:border-box}
.cform input:focus,.cform select:focus,.cform textarea:focus{outline:none;border-color:var(--purple)}
.cform button{align-self:flex-start;border:0;cursor:pointer;font-family:inherit}
.cform .hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.form-note{font-size:13.5px;color:var(--muted);margin:0}
.form-note.err{color:#c4003b;font-size:14.5px}
.cform button:disabled{opacity:.6;cursor:wait}
@media(max-width:700px){.cform .row2{grid-template-columns:1fr}}

/* membership */
.tier-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-items:start}
.tier{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:26px 24px;display:flex;flex-direction:column;gap:8px}
.tier.tier-top{background:linear-gradient(160deg,var(--purple-soft),var(--card) 45%);border-color:var(--purple)}
.tier .num{font-family:"IBM Plex Mono",monospace;font-size:12px;color:var(--muted);letter-spacing:.1em;text-transform:uppercase}
.tier h3{margin:2px 0 0}
.tier .price{font-family:"Bricolage Grotesque",sans-serif;font-size:38px;font-weight:700;margin:4px 0 0;line-height:1.1}
.tier .price span{font-size:15px;font-weight:500;color:var(--muted);margin-left:4px}
.tier .kind{font-family:"IBM Plex Mono",monospace;font-size:12.5px;color:var(--purple);margin:0}
.tier p{font-size:15.5px;margin:0;color:var(--body)}
.tier ul{margin:10px 0 18px;padding-left:18px;font-size:14.5px;color:var(--body)}
.tier li{margin:0 0 7px}
.tier .btn{align-self:flex-start;margin-top:auto}
.tier-note{font-size:14px;color:var(--muted);margin:18px 0 0}
@media(max-width:860px){.tier-grid{grid-template-columns:1fr}}

/* services */
.svc-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.svc{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:26px 24px;display:flex;flex-direction:column;gap:8px}
.svc .num{font-family:"IBM Plex Mono",monospace;font-size:12px;color:var(--muted);letter-spacing:.1em}
.svc h3{margin:2px 0 2px}
.svc p{font-size:15.5px;margin:0;color:var(--body)}
.svc .tag{margin-top:auto;padding-top:14px;font-family:"IBM Plex Mono",monospace;font-size:12.5px;color:var(--purple)}
.svc:nth-child(1){grid-column:span 2;background:linear-gradient(135deg,var(--purple-soft),var(--card) 55%)}
@media(max-width:860px){.svc-grid{grid-template-columns:1fr}.svc:nth-child(1){grid-column:auto}}

/* work cards */
.work-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
a.work{background:var(--card);border:1px solid var(--line);border-radius:20px;position:relative;overflow:hidden;display:flex;flex-direction:column;text-decoration:none;transition:transform .18s ease,box-shadow .18s ease}
a.work:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.work::after{content:"";position:absolute;left:0;right:0;top:0;height:4px;background:var(--grad);opacity:0;transition:opacity .2s}
.work:hover::after{opacity:1}
.work>img{width:100%;aspect-ratio:16/9;object-fit:cover}
.work .body{padding:22px 24px 24px;display:flex;flex-direction:column;flex:1}
.work .client{font-family:"IBM Plex Mono",monospace;font-size:12.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--blue)}
.work h3{font-size:23px;margin:8px 0 8px}
.work p{font-size:15.5px;margin:0 0 16px}
.work .pills{margin-top:auto}
.pill{display:inline-block;font-family:"IBM Plex Mono",monospace;font-size:12.5px;color:var(--ink);
  background:var(--card-2);border-radius:999px;padding:6px 13px;margin:0 6px 6px 0}
.pill-grad{background:var(--grad);color:#fff}
.work-hero{grid-column:1/-1;flex-direction:row}
.work-hero .shot{flex:0 0 44%;position:relative;min-height:300px}
.work-hero .shot img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.work-hero .body{padding:30px 32px}
.work-hero h3{font-size:28px}
@media(max-width:860px){.work-grid{grid-template-columns:1fr}.work-hero{flex-direction:column}
  .work-hero .shot{flex:auto;width:100%;min-height:0;aspect-ratio:16/9}}

/* app grid */
.lib-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
a.app{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;transition:transform .18s ease,box-shadow .18s ease;text-decoration:none;display:block}
a.app:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.app .shot{position:relative;display:block}
.app img{aspect-ratio:4/3;object-fit:cover;width:100%}
.app .play{position:absolute;right:10px;bottom:10px;width:36px;height:36px;border-radius:50%;
  background:rgba(15,10,30,.72);color:#fff;display:grid;place-items:center;font-size:13px;padding-left:2px}
.app:hover .play{background:var(--purple)}
.app .meta{padding:13px 15px;display:flex;align-items:center;justify-content:space-between;gap:8px}
.app .meta b{font-size:14.5px;color:var(--ink);font-weight:600;line-height:1.3}
.app .xr{flex:none;font-family:"IBM Plex Mono",monospace;font-size:11px;padding:3px 9px;border-radius:999px;color:#fff;background:var(--purple)}
.app .xr.ar{background:var(--blue)}
@media(max-width:980px){.lib-grid{grid-template-columns:repeat(2,1fr)}}

/* team */
.team-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
a.tcard{background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column;transition:transform .18s ease,box-shadow .18s ease}
a.tcard:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.tphoto{width:100%;aspect-ratio:1/1;object-fit:cover;display:block}
.tphoto-init{width:100%;aspect-ratio:1/1;background:var(--grad);color:#fff;display:grid;place-items:center;
  font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:64px}
.tcard .tbody{padding:18px 22px 22px;display:flex;flex-direction:column;gap:10px;flex:1}
.av{flex:none;width:58px;height:58px;border-radius:50%;background:var(--grad);color:#fff;display:grid;place-items:center;
  font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:19px}
img.av-photo{object-fit:cover;border:3px solid var(--card);box-shadow:0 6px 18px rgba(25,16,54,.18)}
.tcard b{display:block;color:var(--ink);font-size:19px;font-family:"Bricolage Grotesque",sans-serif}
.tcard .role{font-size:14px;color:var(--muted)}
.tcard p{font-size:14.5px;margin:0;color:var(--body)}
.tcard .go{margin-top:auto;padding-top:8px;font-weight:600;color:var(--purple);font-size:14.5px}
@media(max-width:860px){.team-grid{grid-template-columns:1fr}}
.member-head{display:grid;grid-template-columns:300px 1fr;gap:34px;align-items:center;margin-bottom:8px}
.member-photo{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:24px;border:1px solid var(--line);box-shadow:var(--shadow)}
.member-photo-init{width:100%;aspect-ratio:1/1;border-radius:24px;background:var(--grad);color:#fff;display:grid;place-items:center;
  font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:84px}
@media(max-width:680px){.member-head{grid-template-columns:1fr}.member-photo,.member-photo-init{max-width:340px}}
.link-row{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0 0}
.link-row a{font-family:"IBM Plex Mono",monospace;font-size:13px;text-decoration:none;color:var(--ink);
  border:1.5px solid var(--line);border-radius:999px;padding:7px 15px;background:var(--card)}
.link-row a:hover{border-color:var(--purple);color:var(--purple)}

/* news */
.news-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
a.ncard{background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column;transition:transform .18s ease,box-shadow .18s ease}
a.ncard:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.ncard img{width:100%;aspect-ratio:16/9;object-fit:cover}
.ncard .body{padding:18px 20px 20px;display:flex;flex-direction:column;gap:8px;flex:1}
.ncard time{font-family:"IBM Plex Mono",monospace;font-size:12px;color:var(--muted);letter-spacing:.08em}
.ncard b{font-size:17px;color:var(--ink);font-family:"Bricolage Grotesque",sans-serif;line-height:1.3}
.ncard p{font-size:14px;margin:0;color:var(--body)}
@media(max-width:980px){.news-grid{grid-template-columns:1fr}}

/* process */
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;counter-reset:step}
.step{position:relative;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px}
.step::before{counter-increment:step;content:"0" counter(step);
  font-family:"IBM Plex Mono",monospace;font-size:13px;font-weight:500;
  background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.step h3{font-size:18.5px;margin:10px 0 6px}
.step p{font-size:15px;margin:0;color:var(--body)}
@media(max-width:860px){.steps{grid-template-columns:1fr}}

/* about */
.about-grid{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:start}
.member{display:flex;gap:13px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px;text-decoration:none}
.member .av{width:46px;height:46px;font-size:16px}
.member b{display:block;color:var(--ink);font-size:15.5px}
.member span{font-size:13.5px;color:var(--muted)}
.team-mini{display:grid;grid-template-columns:1fr;gap:12px}
@media(max-width:860px){.about-grid{grid-template-columns:1fr}}

/* project / article detail */
.detail{max-width:860px;margin:0 auto;padding:0 24px}
.detail-head{padding:56px 0 26px}
.detail-hero{border-radius:22px;overflow:hidden;border:1px solid var(--line);margin-bottom:30px}
.detail-hero img{width:100%}
.video{position:relative;border-radius:22px;overflow:hidden;border:1px solid var(--line);margin:0 0 30px;aspect-ratio:16/9;background:#000}
.video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.video-link{position:relative;display:block;border-radius:22px;overflow:hidden;border:1px solid var(--line);margin-bottom:30px}
.video-link img{width:100%;aspect-ratio:16/9;object-fit:cover}
.video-link .play{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:70px;height:70px;border-radius:50%;
  background:rgba(15,10,30,.75);color:#fff;display:grid;place-items:center;font-size:24px;padding-left:4px}
.video-link:hover .play{background:var(--purple)}
.detail .prose{font-size:17.5px}
.detail .prose p{margin-bottom:18px}
.back-row{padding:22px 0 0;display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap}
.detail-cta{margin:44px 0 64px;background:var(--card-2);border:1px solid var(--line);border-radius:22px;padding:30px;display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap}
.detail-cta b{font-family:"Bricolage Grotesque",sans-serif;font-size:21px;color:var(--ink)}
.src-note{font-size:13.5px;color:var(--muted)}

/* contact */
.cta{background:var(--cta-bg);border:1px solid var(--cta-line);border-radius:28px;padding:64px 40px;text-align:center;position:relative;overflow:hidden}
.cta::before{content:"";position:absolute;inset:0;
  background-image:radial-gradient(rgba(255,255,255,.14) 1.2px, transparent 1.2px);background-size:24px 24px;
  -webkit-mask-image:radial-gradient(500px 320px at 50% 0%,#000,transparent 75%);
  mask-image:radial-gradient(500px 320px at 50% 0%,#000,transparent 75%)}
.cta h2{color:var(--cta-ink);position:relative}
.cta p{color:var(--cta-sub);max-width:520px;margin:0 auto 26px;position:relative}
.cta .btn{position:relative}
.socials{display:flex;justify-content:center;gap:20px;margin-top:26px;position:relative;flex-wrap:wrap}
.socials a{color:var(--cta-sub);font-size:14px;text-decoration:none;font-family:"IBM Plex Mono",monospace}
.socials a:hover{color:var(--cta-ink)}

footer{padding:34px 0 48px;font-size:14px;color:var(--muted);border-top:1px solid var(--line);margin-top:64px}
.foot{display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;align-items:center}
footer a{color:var(--muted);text-decoration:none;margin-left:16px}
footer a:hover{color:var(--ink)}

a:focus-visible,.btn:focus-visible{outline:3px solid var(--blue);outline-offset:2px;border-radius:8px}
@media (prefers-reduced-motion: reduce){
  html{scroll-behavior:auto}
  .btn,a.app,a.work,a.tcard,a.ncard,.work::after{transition:none}
}
"""

# ---------------------------------------------------------------- content

SERVICES = [
    ("Digital Twins & VR Facility Tours",
     "Fully modeled, animated, and functional replicas of real facilities — walk the gas turbine room without a hard hat. Built for internal training, stakeholder engagement, and career-fair buzz.",
     "Vistra · Midlothian Power Plant"),
    ("3D Scanning & Reality Capture",
     "Photogrammetry, LiDAR, and Gaussian splatting that turn a real facility into a spatial 3D model you can step inside — then deploy it to web, VR, AR, or Apple Vision Pro for training and visual simulation.",
     "Davis-Besse Nuclear Power Plant"),
    ("Educational XR Games",
     "Mini-game worlds with shared hubs, live leaderboards, and player profiles. Students don't watch the lesson — they live it, then replay to level up.",
     "Recyclotopia · BungaLoad · FantasticWinds"),
    ("Spatial & Live-Data Experiences",
     "Augmented reality and spatial apps that place real-time data in the room around you — from Oracle's Connected Hub on Apple Vision Pro to location-based storytelling and projection games that draw a crowd.",
     "Oracle · StEVie · Sustainaball"),
    ("Events & Community Outreach",
     "We show up with headsets, staff, and experiences that create lines around the booth — career fests, school days, and community events.",
     "Ameren Shawnee · Career Fests · MOSAC"),
]

STEPS = [
    ("Discovery", "A first meeting about your goals, your challenges, and where XR can actually help."),
    ("Concept", "We explore directions together and pick the strongest one."),
    ("Prototype", "An early build you can get your hands on — feedback before anything is locked in."),
    ("Build & refine", "Full experience development, shaped with your team along the way."),
    ("Test & deploy", "User testing plus deployment support — including on-site staffing for your events."),
    ("Keep it fresh", "Short check-ins during development, and quick updates after launch."),
]

TEAM = [
    dict(slug="jason-rodriguez", name="Jason Rodriguez", role="CEO & Co-Founder", init="JR",
         links=[("LinkedIn", "https://www.linkedin.com/in/zpxr/")],
         pills=["Zpryme co-founder", "Energy Thought Summit"],
         paras=[
             "Jason leads Froliq's mission: accelerating clean-energy workforce development and training with virtual and augmented reality.",
             "He's also CEO and co-founder of Zpryme, the Austin research, media, and events company Froliq grew out of — where his team's research has been cited by the New York Times and Fast Company, and where he oversees the Energy Thought Summit, one of the premier energy events in the nation.",
             "If Froliq is showing up at your event with a crate of headsets, Jason probably made it happen."]),
    dict(slug="mark-ishac", name="Mark Ishac", role="XR Creative Lead & Managing Director", init="MI",
         links=[("LinkedIn", "https://www.linkedin.com/in/markishac/")],
         pills=["Creative direction", "MBA · MS MIS"],
         paras=[
             "Mark steers the look, feel, and story of every Froliq experience — navigating emerging technologies to build engaging, educational applications for business and consumer audiences alike.",
             "He doubles as Chief Creative Officer at Zpryme, where he's shaped influential research and premium branding for the energy industry.",
             "Mark holds an MBA and a Master's in Management Information Systems from the University of South Florida, and a BS from the University of Florida's Warrington College of Business."]),
    dict(slug="ines-said", name="Ines Said", role="Lead XR Developer", init="IS",
         links=[("LinkedIn", "https://www.linkedin.com/in/inessaid/"),
                ("inessaid.com", "https://www.inessaid.com"), ("Tanit XR", "https://tanitxr.org")],
         pills=["EE 30 Under 30", "Auggie Awards finalist", "IEEE Best Paper"],
         paras=[
             "Ines works across every part of the development process, combining art and technology to turn overwhelming topics into experiences you can step inside and interact with.",
             "She was named to NAAEE's EE 30 Under 30 (Class of 2025), is a 2026 Auggie Awards finalist for Best Societal Impact, and holds an IEEE Best Paper Award and the GFAA Biennial Excellence Award. She speaks English, Arabic, and French.",
             "Outside Froliq, she's the founder of Tanit XR, a project preserving Tunisia's cultural heritage through 3D scanning and immersive technology — the same reality-capture skills she brings to power plants."]),
    dict(slug="kelly-zhang", name="Kelly Zhang", role="3D Designer / Developer", init="KZ",
         links=[("LinkedIn", "https://www.linkedin.com/in/kelly5zhang/"),
                ("ArtStation", "https://www.artstation.com/kellyzhang324")],
         pills=["3D art + development", "Impact producer"],
         paras=[
             "Kelly builds the worlds: 3D design, animation, and development across Froliq's VR and AR experiences.",
             "An impact producer and XR designer-developer, she moves comfortably from modeling and texturing to shipping the build — the reason Froliq's virtual landfills, wind farms, and living rooms feel like places, not menus."]),
    dict(slug="benito-ramirez", name="Benito Ramirez", role="Account Manager", init="BR",
         links=[("LinkedIn", "https://www.linkedin.com/in/benito-ramirez-iii-63486696/")],
         pills=["Client partnerships"],
         paras=[
             "Benito keeps Froliq's client projects moving — the partner-facing side of every engagement, from first call to on-site delivery.",
             "Texas-based, he works across both Froliq and Zpryme, which means he's usually the first person our utility partners meet and the one who makes sure nothing falls through the cracks."]),
    dict(slug="anthony-cole", name="Anthony Cole", role="Technology Associate", init="AC",
         links=[("LinkedIn", "https://www.linkedin.com/in/anthony-cole-54a163307/")],
         pills=["Builds · deployments · events"],
         paras=[
             "Anthony supports Froliq's builds, deployments, and events — the hands-on work that gets an experience from the studio into a headset at a career fair.",
             "He came up through Zpryme's marketing side, so he brings a communicator's eye to the technology table."]),
    dict(slug="brandon-francis", name="Brandon Francis", role="Technology Associate", init="BF",
         links=[("LinkedIn", "https://www.linkedin.com/in/brandon-francis-854958394/")],
         pills=["BGE workforce demos"],
         paras=[
             "Brandon builds and runs Froliq's VR demos — including workforce-development work with Baltimore Gas and Electric — making sure the experience lands the moment someone puts on the headset.",
             "Live demos are where XR is won or lost, and Brandon is the reason Froliq's booth always has a line."]),
]

NEWS = json.load(open(os.path.join(ASSETS, 'news', 'news.json')))

LOGOS = ["smithsonian.png", "oracle.png", "exelon.png", "smud.png", "vistra.png",
         "ameren.png", "austin-energy.png", "cps.png", "bge.png", "comed.png", "pepco.png",
         "peco.png", "ace.png", "delmarva.png", "nypa.png", "coned.png", "willdan.png",
         "austin-fc.png", "e4.png", "nef.png", "nrel.png", "sew.png"]

# Utility membership tiers, from Chris Holt's "Froliq Utility Membership Page" doc (Nov 2026).
MEMBERSHIP_LOGOS = ["austin-energy.png", "cps.png", "bge.png", "comed.png", "vistra.png",
                    "pepco.png", "smud.png", "ameren.png"]

MEMBERSHIP = [
    dict(level="Level 1", name="Community Partner", price="$20,000", kind="Foundational membership",
         summary="A foundational partnership focused on community outreach, educational engagement, and access to select industry events and VR/AR experiences.",
         items=["Community outreach and educational program participation throughout the membership year.",
                "Access to select physical and virtual events.",
                "Access to existing VR/AR educational experiences.",
                "Utility branding integration into one existing VR/AR experience.",
                "Basic subtitle support for selected VR/AR experiences.",
                "Select annual industry event participation and brand recognition.",
                "One annual speaking or panel opportunity.",
                "Access to industry research and thought leadership.",
                "Select networking opportunities."]),
    dict(level="Level 2", name="Strategic Partner", price="$40,000", kind="Expanded membership",
         summary="An expanded partnership combining community outreach, customized VR/AR experiences, research, event participation, and industry thought leadership.",
         items=["Ongoing VR/AR community outreach and support throughout the membership year.",
                "Participation in EV education and equity initiatives, including EVs for Schools and EVs for Everyone.",
                "Ongoing event promotion, education, and DEI outreach support.",
                "Custom-branded VR/AR experiences.",
                "Development of up to two customized VR/AR experiences annually.",
                "Ongoing VR/AR updates and subtitle integration.",
                "Participation in all designated annual industry events, including ETS and start@ETS.",
                "Premium digital and physical event branding.",
                "Minimum of two speaking opportunities annually.",
                "One customized research paper annually.",
                "Ongoing industry networking and promotional support."]),
    dict(level="Level 3", name="Premier Partner", price="$65,000", kind="Premium membership",
         summary="A comprehensive partnership providing the highest level of visibility, customized experiences, research support, event participation, and year-round strategic engagement.",
         items=["Comprehensive year-round community outreach and educational support.",
                "Expanded participation in EV education and equity initiatives.",
                "Dedicated outreach and promotional support for strategic community initiatives.",
                "Development of up to two customized VR/AR experiences annually, with expanded customization.",
                "Ongoing VR/AR updates, enhancements, and subtitle integration.",
                "Full participation in all designated annual industry events.",
                "Premier digital and physical branding.",
                "Minimum of four speaking opportunities annually.",
                "Up to two customized research papers annually.",
                "Featured research and thought leadership opportunities.",
                "Annual strategic planning session.",
                "Quarterly partnership reviews.",
                "Priority networking and business development support."]),
]

SOCIALS = [
    ("LinkedIn", "https://linkedin.com/company/froliqmedia"),
    ("Instagram", "https://instagram.com/froliqmedia"),
    ("Twitter/X", "https://twitter.com/froliqmedia"),
    ("Facebook", "https://facebook.com/froliqmedia"),
]

PROJECTS = [
    dict(slug="smithsonian-futures", featured=True, hero_card=True,
         client="Smithsonian × Oracle", title="FUTURES Exhibit VR", xr="VR",
         img=("featured", "smithsonian.jpg"), video=None,
         card="Guests walk the lifecycle of energy and water hands-on — and leave knowing the role they play in a clean energy future.",
         pills=["10,000 guests", "600K exhibition visitors"],
         paras=[
             "For the Smithsonian's FUTURES exhibition, we built a fully immersive virtual reality experience with Oracle exploring the lifecycle of energy and water — how we make it, how we use it, and how to conserve it.",
             "Guests stepped into the headset and interacted with everything hands-on. Around 10,000 guests went through the experience, inside an exhibition that welcomed 600,000 visitors.",
             "The goal was simple: help people understand how they use energy — and their own role in building a clean energy future."]),
    dict(slug="oracle-connected-hub", featured=True,
         client="Oracle", title="Connected Hub — Digital Model", xr="AR",
         img=("featured", "oracle.jpg"), video=None,
         card="The digital side of Oracle's miniature living utility: AR overlays and apps for iOS, Windows, and Apple Vision Pro, shown at customer meetings worldwide.",
         pills=["iOS · Windows · Vision Pro", "Shown worldwide"],
         paras=[
             "Oracle's Connected Hub is a miniature living utility neighborhood — real solar panels, wind turbines, EV chargers, and smart homes, all wired into Oracle's actual utility software with live, real-time data.",
             "Froliq built the digital side: the augmented reality overlays and the Connected Hub apps for iOS, Windows, and Apple Vision Pro that let the hub travel anywhere in the world.",
             "It turns complex utility scenarios — an outage from prediction all the way to resolution, a neighborhood full of EVs charging at once — into one simple visual story anyone can follow. Oracle shows it at customer meetings, lab visits, and conferences worldwide."]),
    dict(slug="vistra-midlothian", featured=True,
         client="Vistra", title="Midlothian Digital Twin", xr="VR",
         img=("featured", "vistra.jpg"), video=None,
         card="A VR tour of a combined-cycle power plant with fully modeled, animated enclosures — see the inner workings of systems almost nobody gets to visit in person.",
         pills=["Used by plant leadership", "Training + engagement"],
         paras=[
             "An immersive tour of Vistra's Midlothian combined-cycle power plant. Almost nobody gets to walk into the gas turbine room — the heart of the whole plant — so we brought it into VR, where students, employees, and stakeholders can experience it firsthand, safely.",
             "To build something this accurate we used photogrammetry: hundreds of photos of the real equipment, stitched together into a super detailed 3D model. The enclosures are fully modeled, animated, and functional — down to systems like the lube oil system.",
             "And it isn't a demo on a shelf. Plant managers, directors, and leaders at Vistra use it for internal training, stakeholder engagement, and career-fair buzz."]),
    dict(slug="exelon-stem", featured=True,
         client="Exelon", title="STEM Academy", xr="VR",
         img=("featured", "exelon.jpg"), video=None,
         card="A five-year program across all six Exelon utilities: career fairs and classroom experiences with VR simulations of real utility roles.",
         pills=["6 utilities", "5-year program"],
         paras=[
             "A five-year partnership with Exelon's STEM academy, spanning all six Exelon utilities — Washington DC, Maryland, Pennsylvania, and beyond.",
             "We bring VR simulations of real utility roles to career fairs and classrooms, so students actually get to try the jobs instead of just hearing about them.",
             "It's a proven pathway: students go from STEM exposure to real Exelon careers."]),
    dict(slug="smud-hydropower", featured=True,
         client="SMUD", title="Hydropower VR Tour", xr="VR",
         img=("featured", "smud.jpg"), video="AEKrfJVdzuQ",
         card="A virtual tour of a hydroelectric facility that brings the plant to the people — featured for a full year at the Museum of Science and Curiosity.",
         pills=["~180K visitors / yr"],
         paras=[
             "A VR tour of SMUD's hydroelectric facility, built to meet people where they're at — not everyone can make the trip out to walk a dam, so we bring the facility to them.",
             "The experience was featured at the Museum of Science and Curiosity for a full year, in front of roughly 180,000 annual visitors.",
             "Accessibility and workforce development in one."]),
    dict(slug="nef-minigames", featured=True,
         client="National Energy Foundation", title="Energy Mini-Game Series", xr="VR",
         img=("featured", "nef-hub.jpg"), video=None,
         card="Recyclotopia, BungaLoad, and FantasticWinds in one shared hub — live leaderboards, player profiles, and status badges that keep students replaying to level up.",
         pills=["3 games, 1 hub", "Career fests + TX schools"],
         paras=[
             "A Mario Party-inspired series of energy-education mini-games, all living inside one shared VR hub: students spawn in the middle, see three doors, and point-and-click into whichever game they want.",
             "Recyclotopia puts players in front of a conveyor belt of mixed waste — grab items and sort them into the right bins before they slide past, with a new bin added every level.",
             "BungaLoad turns students into home energy auditors: four rooms, two minutes each, find the energy-wasters and drive the home's meter below 30% to win.",
             "FantasticWinds gives a bird's-eye view of a wind farm — fan the turbines from the front and watch homes light up with every spin.",
             "A live leaderboard tracks the top three players in real time, and every student gets a profile with cumulative stats and status badges — kids replay to level up, and teachers get a quick read on who's engaging. Shown at career fests, Texas schools, and workforce events."]),
    dict(slug="davis-besse-scan", featured=True,
         client="Vistra", title="Davis-Besse Reality Capture", xr="3D SCAN",
         img=("featured", "davis-besse.jpg"), video=None,
         card="We scanned the turbine deck, cooling tower, and more with next-generation cameras — turning a real nuclear facility into a 3D model you can step inside.",
         pills=["PortalCam capture", "Web · VR · AR"],
         paras=[
             "We took next-generation scanning to the Davis-Besse nuclear power plant, capturing the turbine deck, cooling tower, and other facilities with PortalCam.",
             "The scans process into an explorable 3D model — basically a 3D photo of the facility that you can step inside.",
             "From there, it can be built out on web, VR, or AR — whatever fits — for training and visual simulation."]),
    dict(slug="solar-installer-training", featured=True,
         client="Florida Clean Energy Pathways", title="Solar Installer Training", xr="WEB",
         img=("featured", "solar-installer.jpg"), detail_img=("featured", "solar-installer-safety.jpg"),
         app_url="/solar-training/",
         card="A browser-based training module for solar installers: a home tour, the installation itself, and a pre-installation safety check.",
         pills=["Runs in the browser", "3 modules"],
         paras=[
             "A solar installer training module, part of the Florida Clean Energy Pathways. It runs right in the web browser, so trainees can start without a headset or a download.",
             "Three modules walk through the job step by step, with narration: a Solar Foundation Home Tour, the Solar Installation itself, and a Pre-Installation Safety Assessment that starts with putting on the right protective gear.",
             "Best on a computer. The first load downloads the training content, so give it a moment."]),
    dict(slug="weatherization-training", featured=True,
         client="Field Training", title="Weatherization Training", xr="WEB",
         img=("featured", "weatherization.jpg"), detail_img=("featured", "weatherization-menu.jpg"),
         app_url="/weatherization-training/",
         card="Browser-based weatherization training: insulate ducts, attics, and pipes, then find heat leaks with a thermal camera.",
         pills=["Runs in the browser", "4 modules"],
         paras=[
             "A weatherization field training that runs right in the web browser, with a mouse and keyboard. No headset required.",
             "Four modules cover the core jobs: Duct Insulation (wrap and seal supply and return ducts), Attic Insulation (fill the cavity to the target depth), Pipe Insulation (measure, cut, and fit pipe wrap), and Thermal Camera (scan the building and find where heat is leaking out).",
             "Best on a computer. The first load downloads the training content, so give it a moment."]),
    # ------- app library -------
    dict(slug="recyclotopia", client="National Energy Foundation", title="Recyclotopia", xr="VR",
         img=("work", "recyclotopia.jpg"), video="fhi4HOKOqMg",
         card="Sort the conveyor before the landfill wins.",
         pills=["Part of the Energy Mini-Game Series"],
         paras=[
             "A stationary VR game set at a virtual landfill: a conveyor belt of mixed waste rolls past, and players grab items and sort them into the right recycling bins before they slide by.",
             "Every one-minute level gets faster and adds a new bin — paper, metal, compost, and more. Five mistakes and it's game over.",
             "Students walk away knowing their recycling categories, what mis-sorting does to landfill capacity, and that their sorting choices actually matter."]),
    dict(slug="bungaload", client="National Energy Foundation", title="BungaLoad", xr="VR",
         img=("work", "bungaload.jpg"), video=None,
         card="A home energy audit, gamified.",
         pills=["Part of the Energy Mini-Game Series"],
         paras=[
             "BungaLoad drops players into a VR home — bedroom, living room, bathroom, kitchen — and hands them the job of an energy auditor.",
             "Two minutes per room to spot the energy-wasters: lights left on, hungry appliances, leaky faucets. Drive the home's energy use below 30% to win.",
             "Along the way, students learn the practical stuff — switch off lamps, adjust the thermostat, fix the leak — and watch each room's fixes add up on the whole-home meter."]),
    dict(slug="fantasticwinds", client="National Energy Foundation", title="FantasticWinds", xr="VR",
         img=("work", "fantasticwinds.jpg"), video=None,
         card="Fan the turbines, power the town.",
         pills=["Part of the Energy Mini-Game Series"],
         paras=[
             "FantasticWinds gives players a bird's-eye view of a wind farm — and a virtual fan. Fan each turbine from the front and it spins; spin enough of them and buildings light up below to show homes being powered.",
             "Five levels, one minute each, with more turbines every round. Fan from the wrong side or miss one five times and it's game over.",
             "The core lesson sticks because you feel it: turbines only make power when the wind hits the blades right — and X turbines spinning means Y homes powered."]),
    dict(slug="current-cruisers", client="Froliq Originals", title="Current Cruisers", xr="VR",
         img=("work", "current-cruisers.jpg"), video="BPOHyw9lNv4",
         card="An EV race against the clock.",
         pills=[],
         paras=[
             "Current Cruisers puts players behind the wheel of an electric vehicle for a race through hills and open road — steering wheel, dash, and all.",
             "It's a crowd favorite at school and outreach events: quick laps, a visible timer, and an easy on-ramp to talking about the EV transition."]),
    dict(slug="pole-climbing", client="Froliq Training", title="Pole Climbing Simulator", xr="VR",
         img=("work", "pole-climbing.jpg"), video="-5-Gv570nFc",
         card="Climb a utility pole — solo or head-to-head.",
         pills=["Single or two player"],
         paras=[
             "Our lineworker pole-climbing simulator starts the way the real job does: check your equipment. Helmet, belt, gloves, hammer — pick the right gear before you ever leave the ground.",
             "Then it's up the pole, with a task list to work through at height. Play it solo as training, or race a second player side by side — which makes it a magnet at career fairs and outreach events."]),
    dict(slug="sustainaball", client="Austin Energy · Austin FC", title="Sustainaball", xr="AR",
         img=("work", "sustainaball.jpg"), video="lU-qdaFcKII",
         card="Projection-based interactive soccer.",
         pills=["~100 students"],
         paras=[
             "Our projection-based interactive soccer game: augmented reality with motion detection, multiplayer-friendly, and a natural crowd magnet at events.",
             "Around 100 students — from 7th grade all the way to college — have played it, picking up sustainability lessons while they compete."]),
    dict(slug="transmission-line-repair", client="Froliq Training", title="Transmission Line Repair", xr="VR",
         img=("work", "transmission-line.jpg"), video="QuTk28Wv9ug",
         card="High-voltage repair training in VR.", pills=[],
         paras=["A VR training experience for transmission line repair — practicing high-risk work in a safe, repeatable virtual environment."]),
    dict(slug="electric-drive", client="Austin Energy", title="Electric Drive", xr="VR",
         img=("work", "electric-drive.jpg"), video="etZPdetz3YM",
         card="An electric-vehicle VR experience.", pills=[],
         paras=["An electric vehicle VR experience built with Austin Energy — putting people behind the wheel of the EV transition."]),
    dict(slug="water-for-humanity", client="Froliq Originals", title="Water for Humanity", xr="VR",
         img=("work", "water-for-humanity.jpg"), video="ZhWtqANRsO8",
         card="An empathy-driven VR story about water.", pills=[],
         paras=["An empathy-driven VR experience that takes the perspective of a water-starved community and their efforts to survive."]),
    dict(slug="bucket-truck", client="Froliq Training", title="Bucket Truck", xr="VR",
         img=("work", "bucket-truck.jpg"), video="9gcM_seGdkg",
         card="Aerial work platform training in VR.", pills=[],
         paras=["Our Aerial Work Platform VR experience puts trainees inside a fully working bucket truck — controls, height, and all — without ever leaving the ground."]),
    dict(slug="electrify-san-antonio", client="San Antonio", title="Electrify San Antonio", xr="AR",
         img=("work", "electrify-san-antonio.jpg"), video="M1GIMDRdtUw",
         card="An AR look at powering San Antonio.", pills=[],
         paras=["An augmented reality experience about electrifying San Antonio — bringing the power system out of the substation and into your hands."]),
    dict(slug="lineman-challenge", client="Froliq Training", title="Lineman Challenge", xr="VR",
         img=("work", "lineman-challenge.jpg"), video="JbaT1e1XYbM",
         card="Step into a lineman's boots.", pills=[],
         paras=["A VR skills challenge that puts players in a lineman's boots — one of the toughest and most important jobs in the utility world."]),
    dict(slug="light-bulb-challenge", client="Froliq Originals", title="Light Bulb Challenge", xr="VR",
         img=("work", "light-bulb-challenge.jpg"), video="5RKfX1Lu_xM",
         card="A fast VR game about efficiency.", pills=[],
         paras=["A fast-paced VR challenge about lighting and energy efficiency — small choices, visible impact."]),
    dict(slug="history-of-energy", client="Froliq Originals", title="History of Energy", xr="VR",
         img=("work", "history-of-energy.jpg"), video="Xa_Zfa1RtRs",
         card="The story of energy, from first fires to the modern grid.", pills=[],
         paras=["How humans have made and used energy, told in VR — from the first fires to the modern grid."]),
    dict(slug="solar-tracker", client="Froliq Originals", title="Solar Tracker", xr="VR",
         img=("work", "solar-tracker.jpg"), video="Buht7EHT2Wk",
         card="Follow the sun in VR.", pills=[],
         paras=["A VR experience about capturing solar energy — and what it takes to follow the sun."]),
    dict(slug="virtual-avatar", client="Froliq Labs", title="Virtual Avatar", xr="VR",
         img=("work", "virtual-avatar.jpg"), video="OzOYFWjIEqM",
         card="Real-time virtual character presence.", pills=[],
         paras=["A Froliq Labs experiment in real-time virtual avatars and character presence."]),
    dict(slug="not-it", client="Froliq Originals", title="Not It — Short VR Film", xr="VR",
         img=("work", "not-it.jpg"), video="HdmBgofsnm4",
         card="A short cinematic VR film.", pills=[],
         paras=["A short cinematic VR film from the Froliq team — storytelling you sit inside of."]),
]

# Library categories: every project gets one; used by the filter chips on the Work page.
CATS = [("twins", "Digital twins & tours"), ("games", "Games"), ("training", "Training sims"),
        ("education", "Education & outreach"), ("films", "Films & labs")]
# Display order (Mark Ishac, Nov 2026: utility clients and workforce training first, about 50/50
# with student-facing work). Projects not listed keep their PROJECTS order after these.
HOME_FEATURED = ["vistra-midlothian", "solar-installer-training", "oracle-connected-hub", "smithsonian-futures"]
WORK_FEATURED = ["smithsonian-futures", "vistra-midlothian", "solar-installer-training", "oracle-connected-hub",
                 "weatherization-training", "davis-besse-scan", "smud-hydropower", "exelon-stem", "nef-minigames"]
HOME_NEWS = ["clean-energy-academy", "ace-celerate", "oracle-outage-ar"]


def ordered(items, order, key="slug"):
    rank = {k: i for i, k in enumerate(order)}
    return sorted(items, key=lambda x: rank.get(x[key], len(order)))


CAT_OF = {
    "vistra-midlothian": "twins", "smud-hydropower": "twins", "davis-besse-scan": "twins",
    "oracle-connected-hub": "twins", "solar-installer-training": "training", "weatherization-training": "training",
    "transmission-line-repair": "training", "bucket-truck": "training",
    "lineman-challenge": "training", "pole-climbing": "training",
    "smithsonian-futures": "education", "exelon-stem": "education",
    "water-for-humanity": "education", "history-of-energy": "education", "solar-tracker": "education",
    "not-it": "films", "virtual-avatar": "films",
}
for _p in PROJECTS:
    _p["cat"] = CAT_OF.get(_p["slug"], "games")

NAV_ITEMS = [("work", "Work"), ("services", "Services"), ("membership", "Membership"),
             ("team", "Team"), ("news", "News"), ("about", "About"), ("contact", "Contact")]

DEFAULT_DESC = ("Froliq is an Austin XR and spatial computing studio building digital twins, VR safety training, 3D scanning, "
                "and educational AR/VR games for utilities and communities.")
OG_IMAGE = f"{SITE_URL}/assets/og.png"

ORG_LD = json.dumps({
    "@context": "https://schema.org", "@type": "Organization",
    "name": "Froliq", "url": SITE_URL, "logo": f"{SITE_URL}/assets/froliq-logo.svg",
    "description": DEFAULT_DESC,
    "address": {"@type": "PostalAddress", "addressLocality": "Austin", "addressRegion": "TX", "addressCountry": "US"},
    "sameAs": [u for _, u in SOCIALS],
    "knowsAbout": ["Virtual Reality Training", "Augmented Reality", "Digital Twins",
                   "3D Scanning", "Photogrammetry", "Utility Workforce Development",
                   "Energy Education", "Extended Reality", "Spatial Computing", "Gaussian Splatting"],
})

# ---------------------------------------------------------------- helpers

def img_src(folder, fname, inline):
    if not inline:
        return f"/assets/{folder}/{fname}"
    raw = open(os.path.join(ASSETS, folder, fname), 'rb').read()
    mime = mimetypes.guess_type(fname)[0] or 'image/jpeg'
    return f"data:{mime};base64," + base64.b64encode(raw).decode()


def href(page, inline):
    # Clean URLs: GitHub Pages serves /about from about.html, so links never show ".html".
    if page == "index":
        return "#/" if inline else "/"
    return f"#/{page}" if inline else f"/{page}"



def contact_href(inline, topic=""):
    """Link to the contact form, optionally preselecting a topic (a membership tier name or 'membership')."""
    base = href("contact", inline)
    return f"{base}?topic={topic.lower().replace(' ', '-')}" if topic and not inline else base

def nav(active, inline):
    links = "".join(
        f'<a class="lnk{" on" if key == active else ""}" href="{href(key, inline)}">{label}</a>'
        for key, label in NAV_ITEMS)
    mob = "".join(f'<a href="{href(key, inline)}">{label}</a>' for key, label in NAV_ITEMS)
    return (f'<nav class="nav"><div class="wrap nav-in">'
            f'<a class="brand" href="{href("index", inline)}" aria-label="Froliq home">{LOGO_SVG}</a>'
            f'{links}<a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a></div>'
            f'<div class="nav-mob wrap">{mob}</div></nav>')


def footer(inline):
    return (f'<footer><div class="wrap foot"><span>© 2026 Froliq · Austin, TX</span>'
            f'<span><a href="{href("work", inline)}">Work</a><a href="{href("news", inline)}">News</a>'
            f'<a href="{href("contact", inline)}">Contact</a></span>'
            f'</div></footer>')


def shell(title, body, active, inline, desc=DEFAULT_DESC, path="", og_image=OG_IMAGE, extra_ld=None):
    canonical = f"{SITE_URL}/{path}" if path else SITE_URL + "/"
    ld = f'<script type="application/ld+json">{ORG_LD}</script>'
    if extra_ld:
        ld += f'<script type="application/ld+json">{extra_ld}</script>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Froliq">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image}">{'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">' if og_image == OG_IMAGE or og_image.endswith("share-2026.jpg") else ''}
<meta name="twitter:card" content="summary_large_image">
{ld}
{FONTS}
<style>{CSS}</style>
</head>
<body>
{nav(active, inline)}
{body}
{footer(inline)}
</body>
</html>
"""


def work_card(p, inline, hero=False):
    pills = "".join(f'<span class="pill">{x}</span>' for x in p["pills"])
    if p.get("video"):
        pills += '<span class="pill pill-grad">▶ Video</span>'
    cls = "work work-hero" if hero else "work"
    f, fn = p["img"]
    img_tag = f'<img src="{img_src(f, fn, inline)}" alt="{p["client"]} — {p["title"]}" loading="lazy">'
    if hero:
        img_tag = f'<span class="shot">{img_tag}</span>'
    return (f'<a class="{cls}" href="{href("project-" + p["slug"], inline)}">'
            f'{img_tag}'
            f'<div class="body"><span class="client">{p["client"]}</span><h3>{p["title"]}</h3>'
            f'<p>{p["card"]}</p><div class="pills">{pills}</div></div></a>')


def app_card(p, inline):
    f, fn = p["img"]
    cls = "xr ar" if p["xr"] == "AR" else "xr"
    play = '<span class="play">▶</span>' if p.get("video") else ''
    return (f'<a class="app" data-cat="{p["cat"]}" href="{href("project-" + p["slug"], inline)}">'
            f'<span class="shot"><img src="{img_src(f, fn, inline)}" alt="{p["title"]} — screenshot" loading="lazy">'
            f'{play}</span>'
            f'<div class="meta"><b>{p["title"]}</b><span class="{cls}">{p["xr"]}</span></div></a>')


def avatar(m, inline, cls="av"):
    photo = os.path.join(ASSETS, 'team', f"{m['slug']}.jpg")
    if os.path.exists(photo):
        return (f'<img class="{cls} av-photo" src="{img_src("team", m["slug"] + ".jpg", inline)}" '
                f'alt="{m["name"]}" loading="lazy">')
    return f'<span class="{cls}">{m["init"]}</span>'


def big_photo(m, inline, cls, init_cls):
    photo = os.path.join(ASSETS, 'team', f"{m['slug']}.jpg")
    if os.path.exists(photo):
        return (f'<img class="{cls}" src="{img_src("team", m["slug"] + ".jpg", inline)}" '
                f'alt="{m["name"]} — {m["role"]}" loading="lazy">')
    return f'<span class="{init_cls}">{m["init"]}</span>'


def team_card(m, inline):
    return (f'<a class="tcard" href="{href("team-" + m["slug"], inline)}">'
            f'{big_photo(m, inline, "tphoto", "tphoto-init")}'
            f'<span class="tbody"><span><b>{m["name"]}</b>'
            f'<span class="role">{m["role"]}</span></span>'
            f'<p>{m["paras"][0]}</p><span class="go">Meet {m["name"].split()[0]} →</span></span></a>')


def news_card(a, inline):
    d = a["date"] or ""
    return (f'<a class="ncard" href="{href("news-" + a["slug"], inline)}">'
            f'<img src="{img_src("news", a["img"], inline)}" alt="{a["title"]}" loading="lazy">'
            f'<div class="body"><time datetime="{d}">{d}</time><b>{a["title"]}</b></div></a>')


LOGO_NAMES = {"ace": "Atlantic City Electric", "nypa": "New York Power Authority", "coned": "Con Edison",
              "bge": "BGE", "cps": "CPS Energy", "comed": "ComEd", "peco": "PECO", "smud": "SMUD",
              "nrel": "NREL", "sew": "SEW", "austin-fc": "Austin FC", "e4": "E4 Youth", "nef": "National Energy Foundation"}


def logo_name(fname):
    key = fname.rsplit(".", 1)[0]
    return LOGO_NAMES.get(key, key.replace("-", " ").title())

def logo_strip(inline, label="Trusted by", logos=None):
    chips = "".join(
        f'<div class="logo-chip"><img src="{img_src("logos", l, inline)}" alt="{logo_name(l)} logo" loading="lazy"></div>'
        for l in (logos or LOGOS))
    return f'<div class="clients"><div class="wrap"><p class="label">{label}</p><div class="logo-row">{chips}</div></div></div>'


def cta_block(inline):
    socials = "".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in SOCIALS)
    return (f'<div class="cta"><h2>It\'s Froliq time!</h2>'
            f'<p>Tell us about your facility, your program, or your event — we\'ll bring the headsets.</p>'
            f'<a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a>'
            f'<div class="socials">{socials}</div></div>')

# ---------------------------------------------------------------- pages

def page_index(inline):
    by_slug = {p["slug"]: p for p in PROJECTS}
    teaser = "".join(work_card(by_slug[s], inline) for s in HOME_FEATURED)
    svc = "".join(
        f'<div class="svc"><span class="num">S{i}</span><h3>{t}</h3><p>{d}</p><span class="tag">{tag}</span></div>'
        for i, (t, d, tag) in enumerate(SERVICES[:3], 1))
    news_by_slug = {a["slug"]: a for a in NEWS}
    news = "".join(news_card(news_by_slug[s], inline) for s in HOME_NEWS)
    body = f"""
<header class="hero"><div class="wrap">
  <div class="hero-grid">
    <div>
      <p class="eyebrow">XR &amp; Spatial Technologies · Austin, TX</p>
      <h1>Step inside the <span class="grad-text">future of energy</span>.</h1>
      <p class="lede">Froliq builds spatial computing experiences — digital twins, immersive training, and educational XR games — for utilities and communities, turning the most complex systems into places anyone can walk through.</p>
      <div class="hero-cta">
        <a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a>
        <a class="btn btn-ghost" href="{href('work', inline)}">See the work</a>
      </div>
    </div>
    <div class="hero-video">
      <video autoplay muted loop playsinline poster="{img_src('video', 'reel-poster.jpg', inline)}" aria-label="Reel of Froliq XR experiences in action">
        <source src="{img_src('video', 'froliq-reel.mp4', inline)}" type="video/mp4">
      </video>
      <span class="reel-tag">Froliq in the field</span>
    </div>
  </div>
  <div class="stats">
    <div class="stat"><b>10,000+</b><span>immersive energy learning experiences delivered</span></div>
    <div class="stat"><b>5 Years</b><span>enterprise-scale learning across Exelon's utility network</span></div>
    <div class="stat"><b>180K</b><span>annual reach through utility-powered community engagement</span></div>
    <div class="stat"><b>4 Platforms</b><span>scalable immersive learning across VR, AR, desktop and mobile</span></div>
  </div>
</div></header>
{logo_strip(inline)}
<section><div class="wrap">
  <div class="sec-head"><p class="eyebrow">Featured work</p><h2>From the Smithsonian to the switchyard.</h2></div>
  <div class="work-grid">{teaser}</div>
  <p class="sec-foot"><a class="arrow-lnk" href="{href('work', inline)}">See all work →</a></p>
</div></section>
<section><div class="wrap">
  <div class="sec-head"><p class="eyebrow">What we do</p><h2>Complex systems, made playable.</h2></div>
  <div class="svc-grid">{svc}</div>
  <p class="sec-foot"><a class="arrow-lnk" href="{href('services', inline)}">All five services →</a></p>
</div></section>
<section><div class="wrap">
  <div class="sec-head"><p class="eyebrow">News</p><h2>Fresh from the field.</h2></div>
  <div class="news-grid">{news}</div>
  <p class="sec-foot"><a class="arrow-lnk" href="{href('news', inline)}">All news →</a></p>
</div></section>
<section><div class="wrap">{cta_block(inline)}</div></section>
<script>if(matchMedia('(prefers-reduced-motion: reduce)').matches){{document.querySelectorAll('.hero-video video').forEach(function(v){{v.removeAttribute('autoplay');v.pause()}})}}</script>"""
    return shell("Froliq | VR & AR Training for Energy and Utilities", body, None, inline,
                 desc=DEFAULT_DESC, path="")


def page_work(inline):
    featured = ordered([p for p in PROJECTS if p.get("featured")], WORK_FEATURED)
    cards = "".join(work_card(p, inline, hero=p.get("hero_card", False)) for p in featured)
    lib_cards = "".join(app_card(p, inline) for p in PROJECTS)
    chips = '<button class="fchip" data-cat="all" type="button">All</button>' + "".join(
        f'<button class="fchip" data-cat="{key}" type="button">{label}</button>' for key, label in CATS)
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">Featured work</p>
  <h1>From the Smithsonian to the switchyard.</h1>
  <p class="sub">Every project — client programs, games, training sims — lives on this page, and each one has its own story. Start with the highlights, or filter the full library below.</p>
</div></header>
<section style="padding-top:34px"><div class="wrap"><div class="work-grid">{cards}</div></div></section>
<section style="padding-top:0" id="library"><div class="wrap">
  <div class="sec-head"><p class="eyebrow">The full library</p><h2>Built to transform.</h2>
  <p>Designed to scale. Explore how we're turning bold ideas into scalable technologies, immersive experiences, and solutions built for real-world impact.</p></div>
  <div class="filters">{chips}</div>
  <div class="lib-grid" id="lib">{lib_cards}</div>
</div></section>
<script>(function(){{var chips=document.querySelectorAll('.fchip'),cards=document.querySelectorAll('#lib .app');
function sel(c){{chips.forEach(function(x){{x.classList.toggle('on',x.dataset.cat===c)}});
cards.forEach(function(a){{a.hidden=(c!=='all'&&a.dataset.cat!==c)}})}}
chips.forEach(function(x){{x.addEventListener('click',function(){{sel(x.dataset.cat)}})}});
var h=(location.hash||'').replace('#','');
sel(['twins','games','training','education','films'].indexOf(h)>=0?h:'all');
}})()</script>"""
    return shell("XR Projects for Utilities & Communities | Froliq", body, "work", inline,
                 desc="Digital twins, VR facility tours, training sims, and energy-education games built with the Smithsonian, Oracle, Exelon, SMUD, Vistra, and more.",
                 path="work")


def page_services(inline):
    svc = "".join(
        f'<div class="svc"><span class="num">S{i}</span><h3>{t}</h3><p>{d}</p><span class="tag">{tag}</span></div>'
        for i, (t, d, tag) in enumerate(SERVICES, 1))
    steps = "".join(f'<div class="step"><h3>{t}</h3><p>{d}</p></div>' for t, d in STEPS)
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">What we do</p>
  <h1>Complex systems, made playable.</h1>
  <p class="sub">Five ways we put people inside the story — from power-plant floors to classroom headsets.</p>
</div></header>
<section style="padding-top:34px"><div class="wrap"><div class="svc-grid">{svc}</div></div></section>
<section><div class="wrap">
  <div class="sec-head"><p class="eyebrow">How we work</p><h2>A simple process, start to ship.</h2>
  <p>You see it early, you shape it often, and we're there on the day it goes live.</p></div>
  <div class="steps">{steps}</div>
</div></section>
<section><div class="wrap">{cta_block(inline)}</div></section>"""
    return shell("Digital Twins, VR Training & 3D Scanning Services | Froliq", body, "services", inline,
                 desc="Froliq's services: digital twins and VR facility tours, 3D scanning and reality capture, educational XR games, spatial and AR live-data experiences, and event outreach.",
                 path="services")


def page_team(inline):
    cards = "".join(team_card(m, inline) for m in TEAM)
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">The team</p>
  <h1>The people behind the headsets.</h1>
  <p class="sub">Artists, developers, and energy nerds in Austin, TX — every one of them has run a demo with a line around the booth.</p>
</div></header>
<section style="padding-top:34px"><div class="wrap"><div class="team-grid">{cards}</div></div></section>
<section><div class="wrap">{cta_block(inline)}</div></section>"""
    return shell("Meet the Team | Froliq", body, "team", inline,
                 desc="The Froliq team: XR developers, 3D artists, creative leads, and client partners building VR and AR for energy and education in Austin, TX.",
                 path="team")


def page_member(m, inline):
    pills = "".join(f'<span class="pill">{x}</span>' for x in m["pills"])
    prose = "".join(f"<p>{para}</p>" for para in m["paras"])
    links = "".join(f'<a href="{u}" rel="noopener" target="_blank">{n} ↗</a>' for n, u in m["links"])
    link_row = f'<div class="link-row">{links}</div>' if links else ''
    person_ld = json.dumps({
        "@context": "https://schema.org", "@type": "Person",
        "name": m["name"], "jobTitle": m["role"],
        "worksFor": {"@type": "Organization", "name": "Froliq", "url": SITE_URL},
        "url": f"{SITE_URL}/team-{m['slug']}",
        "sameAs": [u for _, u in m["links"]],
    })
    body = f"""
<div class="detail">
  <div class="detail-head">
    <div class="member-head">{big_photo(m, inline, "member-photo", "member-photo-init")}
      <div><p class="eyebrow" style="margin-bottom:6px">{m["role"]}</p><h1 style="margin:0">{m["name"]}</h1>
      <div class="pills" style="margin-top:16px">{pills}</div>
      {link_row}</div>
    </div>
  </div>
  <div class="prose">{prose}</div>
  <div class="detail-cta"><b>Work with {m["name"].split()[0]} and the team</b><a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a></div>
  <div class="back-row"><a class="arrow-lnk" href="{href('team', inline)}">← The whole team</a><a class="arrow-lnk" href="{href('work', inline)}">See the work →</a></div>
</div>"""
    return shell(f'{m["name"]} — {m["role"]} | Froliq', body, "team", inline,
                 desc=m["paras"][0][:155], path=f"team-{m['slug']}", extra_ld=person_ld)


def page_news(inline):
    cards = "".join(news_card(a, inline) for a in NEWS)
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">News &amp; events</p>
  <h1>Fresh from the field.</h1>
  <p class="sub">Launches, partnerships, and the events where Froliq showed up with headsets.</p>
  <p class="sec-foot"><a class="arrow-lnk" href="{href('year-2026', inline)}">Our 2026, month by month →</a></p>
</div></header>
<section style="padding-top:34px"><div class="wrap"><div class="news-grid">{cards}</div></div></section>"""
    return shell("News & Events | Froliq", body, "news", inline,
                 desc="Froliq news: Oracle AR launches, the Smithsonian FUTURES exhibit, SXSW, and more from the Austin XR studio for energy and education.",
                 path="news")


def page_article(a, inline):
    prose = "".join(f"<p>{para}</p>" for para in a["paras"])
    d = a["date"] or ""
    art_ld = json.dumps({
        "@context": "https://schema.org", "@type": "NewsArticle",
        "headline": a["title"], "datePublished": d,
        "image": f"{SITE_URL}/assets/news/{a['img']}",
        "publisher": {"@type": "Organization", "name": "Froliq", "url": SITE_URL},
        "mainEntityOfPage": f"{SITE_URL}/news-{a['slug']}",
    })
    body = f"""
<div class="detail">
  <div class="detail-head">
    <p class="eyebrow">News · <time datetime="{d}">{d}</time></p>
    <h1>{a["title"]}</h1>
  </div>
  <div class="detail-hero"><img src="{img_src('news', a['img'], inline)}" alt="{a['title']}"></div>
  <div class="prose">{prose}</div>
  <p class="src-note">Originally published at <a href="{a["source"]}" rel="noopener">{a["source"].split("//")[1].split("/")[0]}</a>.</p>
  <div class="detail-cta"><b>Want Froliq at your next event?</b><a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a></div>
  <div class="back-row"><a class="arrow-lnk" href="{href('news', inline)}">← All news</a><a class="arrow-lnk" href="{href('contact', inline)}">Get in touch →</a></div>
</div>"""
    return shell(f'{a["title"]} | Froliq News', body, "news", inline,
                 desc=(a["desc"] or a["paras"][0])[:155], path=f"news-{a['slug']}",
                 og_image=f"{SITE_URL}/assets/news/{a['img']}", extra_ld=art_ld)


def page_about(inline):
    minis = "".join(
        f'<a class="member" href="{href("team-" + m["slug"], inline)}">{avatar(m, inline)}'
        f'<span><b>{m["name"]}</b><span>{m["role"]}</span></span></a>'
        for m in TEAM[:4])
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">About Froliq</p>
  <h1>Born in Austin. At home in headsets.</h1>
</div></header>
<section style="padding-top:24px"><div class="wrap about-grid">
  <div>
    <p>Froliq was born out of Zpryme, the Austin-based energy research, media, and events company, and launched as its standalone XR brand to build education, engagement, and training experiences in VR and AR.</p>
    <p>Today that work is spatial computing: we scan real places into 3D, then build the experiences that live inside them, on Meta Quest, Apple Vision Pro, phones, and the web.</p>
    <p>A lot of our work is digital twins and training tools for energy, utilities, and infrastructure — and just as much is educational XR for nonprofits and communities who want complex topics made simple and fun.</p>
    <p>We show up in person, too: outreach events, conferences, schools. At the core it's always the same — learning, safety, and helping the next generation feel confident stepping into complex fields.</p>
  </div>
  <div><h3 style="margin-bottom:14px">The team</h3><div class="team-mini">{minis}</div>
  <p class="sec-foot"><a class="arrow-lnk" href="{href('team', inline)}">Meet everyone →</a></p></div>
</div></section>
{logo_strip(inline, label="Partners & clients")}
<section><div class="wrap">{cta_block(inline)}</div></section>"""
    return shell("About Froliq | Austin XR Studio", body, "about", inline,
                 desc="Froliq is Zpryme's XR and spatial computing studio in Austin, TX — building VR, AR, and Apple Vision Pro experiences for clean-energy workforce development, education, and community outreach.",
                 path="about")


def page_membership(inline):
    tiers = "".join(
        f'<div class="tier{" tier-top" if i == len(MEMBERSHIP) - 1 else ""}">'
        f'<span class="num">{t["level"]}</span><h3>{t["name"]}</h3>'
        f'<p class="price">{t["price"]}<span>/year</span></p>'
        f'<p class="kind">{t["kind"]}</p><p>{t["summary"]}</p>'
        f'<ul>{"".join(f"<li>{x}</li>" for x in t["items"])}</ul>'
        f'<a class="btn btn-grad" href="{contact_href(inline, t["name"])}">Become a member</a></div>'
        for i, t in enumerate(MEMBERSHIP))
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">Utility membership</p>
  <h1>Partner with Froliq all year.</h1>
  <p class="sub">Three membership levels for utilities: community outreach, VR/AR experiences, research, and industry events, bundled into one annual partnership.</p>
  <p style="margin-top:22px"><a class="btn btn-grad" href="{contact_href(inline, 'membership')}">Contact us about membership</a></p>
</div></header>
<section style="padding-top:34px"><div class="wrap">
  <div class="tier-grid">{tiers}</div>
  <p class="tier-note">All deliverables are based on a 12-month membership period.</p>
</div></section>
<div style="height:56px"></div>
{logo_strip(inline, label="Trusted members", logos=MEMBERSHIP_LOGOS)}"""
    return shell("Utility Membership | Froliq", body, "membership", inline,
                 desc="Froliq utility membership: Community Partner, Strategic Partner, and Premier Partner levels for community outreach, VR/AR experiences, research, and industry events.",
                 path="membership")


CONTACT_TOPICS = [("demo", "Request a demo"), ("membership", "Utility membership (not sure which level yet)")] + \
    [(t["name"].lower().replace(" ", "-"), f"Membership: {t['name']} ({t['price']}/year)") for t in MEMBERSHIP] + \
    [("project", "A project or partnership"), ("other", "Something else")]


def contact_form():
    opts = "".join(f'<option value="{k}">{label}</option>' for k, label in CONTACT_TOPICS)
    return f"""<form class="cform" action="{FORM_ENDPOINT}" method="POST">
  <input type="hidden" name="access_key" value="{WEB3FORMS_KEY}">
  <input type="hidden" name="subject" value="New message from frlq.co">
  <input type="hidden" name="from_name" value="frlq.co contact form">
  <input type="hidden" name="redirect" value="{SITE_URL}/thanks">
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="row2">
    <label>Name<input name="name" required autocomplete="name"></label>
    <label>Email<input type="email" name="email" required autocomplete="email"></label>
  </div>
  <div class="row2">
    <label>Organization<input name="organization" autocomplete="organization"></label>
    <label>What can we help with?<select name="topic" id="topic">{opts}</select></label>
  </div>
  <label>Message<textarea name="message" rows="6" required placeholder="Tell us about your facility, your program, or your event."></textarea></label>
  <button class="btn btn-grad" type="submit">Send message</button>
  <p class="form-note" id="form-status" role="status">Your message goes straight to the Froliq team.</p>
</form>
<script>(function(){{var t=new URLSearchParams(location.search).get('topic'),s=document.getElementById('topic');
if(t&&s&&s.querySelector('option[value="'+t+'"]'))s.value=t;
var f=document.querySelector('.cform'),b=f.querySelector('button'),st=document.getElementById('form-status');
f.addEventListener('submit',function(e){{
  e.preventDefault();
  f.querySelector('[name=subject]').value='frlq.co: '+s.options[s.selectedIndex].text;
  var data=Object.fromEntries(new FormData(f));data.topic=s.options[s.selectedIndex].text;
  b.disabled=true;b.textContent='Sending…';st.classList.remove('err');
  fetch(f.action,{{method:'POST',headers:{{'Content-Type':'application/json',Accept:'application/json'}},body:JSON.stringify(data)}})
  .then(function(r){{return r.json()}}).then(function(j){{
    if(j.success){{location.href='/thanks';return}}throw new Error(j.message||'failed')}})
  .catch(function(){{
    b.disabled=false;b.textContent='Send message';st.classList.add('err');
    st.innerHTML='Sorry, that didn\u2019t go through. Please try again, or email us directly at <a href="mailto:{FORM_EMAIL}">{FORM_EMAIL}</a>.'}});
}});}})();</script>"""

def page_thanks(inline):
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">Message sent</p>
  <h1>Thanks! We got it.</h1>
  <p class="sub">Your message is with the Froliq team. We'll get back to you soon.</p>
  <p style="margin-top:22px"><a class="btn btn-grad" href="{href('work', inline)}">See our work</a></p>
</div></header>"""
    return shell("Thanks | Froliq", body, "", inline, path="thanks")


def page_contact(inline):
    body = f"""
<header class="page-head"><div class="wrap">
  <p class="eyebrow">Contact</p>
  <h1>Let's build something people remember.</h1>
  <p class="sub">A facility to scan, a program to gamify, an event that needs a line around the booth — tell us what you're planning.</p>
</div></header>
<section style="padding-top:34px"><div class="wrap">{contact_form()}</div></section>"""
    return shell("Contact Froliq | Request a Demo", body, "contact", inline,
                 desc="Talk to Froliq about VR training, digital twins, 3D scanning, or XR for your next event. Austin, TX.",
                 path="contact")


def page_project(p, inline):
    f, fn = p["img"]
    pills = "".join(f'<span class="pill">{x}</span>' for x in p["pills"])
    prose = "".join(f"<p>{para}</p>" for para in p["paras"])
    if p.get("video"):
        if inline:
            media = (f'<a class="video-link" href="https://youtu.be/{p["video"]}" rel="noopener" target="_blank">'
                     f'<img src="{img_src(f, fn, inline)}" alt="{p["title"]}"><span class="play">▶</span></a>')
        else:
            media = (f'<div class="video"><iframe src="https://www.youtube.com/embed/{p["video"]}" '
                     f'title="{p["title"]} — video" loading="lazy" allowfullscreen '
                     f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>')
    else:
        df, dfn = p.get("detail_img", p["img"])
        media = f'<div class="detail-hero"><img src="{img_src(df, dfn, inline)}" alt="{p["title"]}"></div>'
    back = href("work", inline)
    if not p.get("featured") and not inline:
        back += "#library"
    back_label = "← All work"
    launch = (f'<p style="margin-top:18px"><a class="btn btn-grad" href="{p["app_url"]}" target="_blank" rel="noopener">Launch the app ↗</a></p>'
              if p.get("app_url") else "")
    body = f"""
<div class="detail">
  <div class="detail-head">
    <p class="eyebrow">{p["client"]} · {p["xr"]}</p>
    <h1>{p["title"]}</h1>
    <div class="pills">{pills}</div>
    {launch}
  </div>
  {media}
  <div class="prose">{prose}</div>
  <div class="detail-cta"><b>Want something like this?</b><a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a></div>
  <div class="back-row"><a class="arrow-lnk" href="{back}">{back_label}</a><a class="arrow-lnk" href="{href('contact', inline)}">Get in touch →</a></div>
</div>"""
    return shell(f'{p["title"]} — {p["client"]} | Froliq', body,
                 "work", inline,
                 desc=p["card"][:155], path=f"project-{p['slug']}",
                 og_image=f"{SITE_URL}/assets/{f}/{fn}")

# ---------------------------------------------------------------- build

# ---------------------------------------------------------------- Our 2026 (year in review)
# Sourced from Jason's and Froliq's public LinkedIn posts. Months are approximate
# (LinkedIn shows relative dates). "st" = US state, used for the counter.
Y26 = [
    ("01", "January", ("featured", "vistra.jpg", "Vistra digital twin tour"), [
        dict(t="First in-person demo at Vistra HQ", where="Dallas, TX", w="Vistra Corp.", st="TX", ev=True,
             d="A session with one of our newest partners. Mark, Ines and Kelly walked Vistra's team through the work in headset."),
        dict(t="Texas School for the Deaf, on film", where="Austin, TX", w="Austin Energy EVs for Schools · E4 Youth", st="TX",
             d="The recap video of our EVs for Schools workshop with middle schoolers at Texas School for the Deaf came out, shot by E4 Youth."),
    ]),
    ("02", "February", None, [
        dict(t="Austin Youth Career Fest", where="Austin, TX", w="Austin Energy · E4 Youth", st="TX", ev=True,
             d="An immersive lab where students tried out career paths across the utility sector."),
        dict(t="Hands-On Renewable Energy Workshop", where="Austin, TX", w="EcoRise · Austin ISD", st="TX", ev=True,
             d="Austin ISD teachers got hands-on with immersive learning for clean energy careers."),
        dict(t="Texas Green Careers Academy grant", where="Texas", w="EcoRise · Austin Energy · Groundswell", st="TX",
             d="EcoRise won a two-year grant from the Gulf Research Program of the National Academies. Froliq is on the team, helping reach 12,000 students in Central Texas, Galveston and the Rio Grande Valley."),
        dict(t="AESP Annual", where="San Diego, CA", w="AESP", st="CA", ev=True,
             d="Demos on the show floor all week, and Mark brought the beach to the booth."),
        dict(t="CIAA Tech Summit", where="Baltimore, MD", w="BGE", st="MD", ev=True,
             d="A VR activation with BGE showing students where careers in energy can take them."),
        dict(t="Dalkia comes to Austin", where="Austin, TX", w="Dalkia", st="TX",
             d="A new partnership kicked off with a visit to the studio."),
    ]),
    ("03", "March", None, [
        dict(t="Back at Texas School for the Deaf", where="Austin, TX", w="Austin Energy EVs for Schools", st="TX", ev=True,
             d="Our second visit, this time with the high schoolers: EV demos outside, an EV driving simulation and floor soccer inside, and a very bright group of students."),
        dict(t="Pathways to Professions Career Expo", where="Romeoville, IL", w="ComEd", st="IL", ev=True,
             d="Utility career simulations for students with ComEd's workforce development team."),
        dict(t="Girl Scouts patch program day", where="San Antonio, TX", w="CPS Energy · E4 Youth", st="TX", ev=True,
             d="Environmental awareness and energy conservation with the Girl Scouts of Southwest Texas."),
        dict(t="Overton Elementary STEM day", where="Austin, TX", w="Austin Energy EVs for Schools", st="TX", ev=True,
             d="Our youngest crowd of the year, and some of the best questions."),
    ]),
    ("04", "April", None, [
        dict(t="Connected Hub at Oracle Edge", where="", w="Oracle", st="", ev=True, link="project-oracle-connected-hub",
             d="Oracle's utilities team demoed our multi-platform Connected Hub AR app in the industry solutions showcase. Built by Ines and Kelly."),
        dict(t="Navarro Early College High School", where="Austin, TX", w="EcoRise · E4 Youth", st="TX", ev=True,
             d="Sparking curiosity about clean energy careers with Central Texas students."),
        dict(t="In the Lonestar Journal", where="Austin, TX", w="Texas School for the Deaf", st="TX",
             d="The school's journal featured the EVs for Schools workshop and its immersive side."),
    ]),
    ("05", "May", None, [
        dict(t="ETS26 innovation showcase", where="San Antonio, TX", w="Zpryme · Austin Energy", st="TX", ev=True, link="project-sustainaball",
             d="Ines presented her photogrammetry work with Froliq on stage. Attendees played Sustainaball, our AR soccer game, and the whole remote team finally met in person. Jason moderated the digital twin panel with VIA, Esri and NYPA."),
        dict(t="Urban League Industry STEM Day", where="Pennsylvania", w="PECO", st="PA", ev=True,
             d="Students tried the EV, bucket truck and wind apps with PECO's workforce development team."),
        dict(t="Bring Your Kid to Work Day", where="Baltimore, MD", w="BGE", st="MD", ev=True,
             d="Kids got to be a drone pilot, an EV driver and a line worker for a day."),
        dict(t="Rockville Science Day", where="Rockville, MD", w="Pepco", st="MD", ev=True,
             d="The 35th annual science day, with our STEM and utility career simulations."),
        dict(t="Austin Youth Climate Council", where="Austin, TX", w="EcoRise · Austin Energy", st="TX", ev=True,
             d="Sustainability, electrification and career pathways for a year-long cohort of high school leaders."),
    ]),
    ("06", "June", None, [
        dict(t="Sustainaball at the AWE Playground", where="AWE USA 2026, Long Beach, CA", w="Austin Energy", st="CA", ev=True, link="project-sustainaball",
             d="Our first time on the AWE Playground, at Playground 16, June 15 to 18. Sustainaball is the soccer game Ines and Kelly built with Austin Energy: your body is the controller, you score the sustainaballs and dodge the carbon-heavy unsustainaballs. Mark brought it into the real world."),
        dict(t="EcoRise interns at Austin Energy HQ", where="Austin, TX", w="EcoRise · Austin Energy · E4 Youth", st="TX", ev=True,
             d="Career visibility for the summer's green career interns."),
        dict(t="Green Career interns at CPS Energy", where="San Antonio, TX", w="EcoRise · CPS Energy", st="TX", ev=True,
             d="Twenty interns explored sustainable energy systems in VR."),
        dict(t="Sophomore Externship Experience", where="Baltimore, MD", w="BGE", st="MD", ev=True,
             d="Immersive career learning for BGE's SEE students at headquarters."),
    ]),
    ("07", "July", None, [
        dict(t="Shawnee Clean Energy Event", where="Anna, IL", w="Ameren Illinois · SEEL", st="IL", ev=True,
             d="Kids in a bucket truck, families playing Energy Bingo, and first-time VR users learning how power reaches their homes."),
        dict(t="A Chance In Life", where="Staten Island, NY", w="Willdan Clean Energy Academy · LIFE3 · EEDC", st="NY", ev=True,
             d="Training staff and students on VR HVAC, drone and weatherization applications."),
        dict(t="High School Career Academy", where="Baltimore, MD", w="BGE", st="MD", ev=True,
             d="Utility career apps for students learning the trades from industry professionals."),
        dict(t="Youth Code Camp", where="Huston-Tillotson University, Austin, TX", w="Austin Energy EVs for Schools · E4 Youth", st="TX", ev=True,
             d="A summer tradition with the EVs for Schools team."),
        dict(t="Next Gen Academy", where="Austin, TX", w="Boys &amp; Girls Clubs of the Austin Area · Austin Energy", st="TX", ev=True,
             d="Career paths in EVs, clean tech and utilities."),
        dict(t="National Intern Day", where="San Antonio, TX", w="CPS Energy · E4 Youth", st="TX", ev=True,
             d="Utility training, STEM and career exploration apps with CPS Energy's interns."),
    ]),
    ("08", "August", None, [
        dict(t="Pepco STEM Academy", where="Washington, D.C.", w="Pepco · Exelon Foundation · E4 Youth", st="DC", ev=True,
             d="One hundred high school students ran utility career simulations and energy games."),
        dict(t="ACE-Celerate", where="New Jersey", w="Atlantic City Electric · E4 Youth", st="NJ", ev=True, link="news-ace-celerate",
             d="Two hundred high school students learned about careers in the utility industry."),
        dict(t="VR for Austin ISD STEM teachers", where="Austin, TX", w="EcoRise · Austin ISD", st="TX", ev=True, link="news-austin-isd-ecorise",
             d="Teachers got access to VR apps for career exploration in utilities and clean energy."),
        dict(t="HVAC graduates train in simulation", where="New York", w="Willdan Clean Energy Academy · A Chance In Life", st="NY", ev=True, link="news-clean-energy-academy",
             d="Graduates of a 30-hour HVAC Systems course used simulation training to make the skills stick."),
    ]),
    ("09", "September", None, [
        dict(t="A PortalCam joins the kit", where="", w="XGRIDS", st="",
             d="Ines and Kelly started testing the PortalCam. Scans that used to take days now take minutes."),
        dict(t="Scanning a nuclear power plant", where="", w="", st="",
             d="Then the PortalCam went to work. Ines scanned a working nuclear power plant in 3D, from the cooling tower to the control room."),
        dict(t="Pathways to Power at NY Climate Week", where="New York, NY", w="Clean Energy Academy", st="NY", ev=True,
             d="Our latest interactive training, demoed at an event all about the clean energy workforce."),
    ]),
    ("10", "October", None, [
        dict(t="Future Forward: Clean Energy Careers Showcase", where="University of Central Florida", w="AESP · Julius", st="FL", ev=True,
             d="Solar installation, EV driving, drone and weatherization apps for Florida's future energy leaders."),
        dict(t="Solar modules for Florida Clean Energy Pathways", where="Online", w="AESP · Julius", st="", ev=True, link="project-solar-installer-training",
             d="We presented our web-based solar installation modules to trainees and heard their questions and career plans."),
        dict(t="Maryland Business Roundtable Industry Day", where="Maryland", w="Pepco · BGE", st="MD", ev=True,
             d="Flying drones, driving EVs and clearing branches off power lines."),
        dict(t="Pepco Design Challenge", where="H.D. Woodson High School, Washington, D.C.", w="Pepco", st="DC", ev=True,
             d="Careers in Energy Week: students met Pepco employees, took on a design challenge and tried several utility VR experiences."),
        dict(t="Austin Forum on Technology &amp; Society", where="Austin Energy HQ, Austin, TX", w="Austin Energy · E4 Youth", st="TX", ev=True,
             d="Our latest VR training and clean energy demos for a crowd of the tech-expert and the tech-curious."),
        dict(t="Career fair at Waubonsee Community College", where="Illinois", w="ComEd", st="IL", ev=True,
             d="Utility career and energy education apps for students at the fair."),
    ]),
    ("11", "November", None, [
        dict(t="Careers in Energy Week Expo", where="Newark, DE", w="Delmarva Power · Exelon · E4 Youth", st="DE", ev=True,
             d="Students stepped into real energy roles and saw how STEM powers the grid."),
        dict(t="GrillsGiving Kids Zone", where="San Antonio, TX", w="CPS Energy · Zpryme", st="TX", ev=True,
             d="We helped sponsor and run the Kids Zone at CPS Energy's BBQ fundraiser for families who need help with their energy bills."),
        dict(t="Core 4", where="San Antonio, TX", w="Zpryme", st="TX", ev=True,
             d="Energy career apps for San Antonio students."),
        dict(t="Austin FC × Austin Energy", where="Austin, TX", w="Austin FC · Austin Energy · Boys &amp; Girls Clubs", st="TX", ev=True,
             d="Electrification, sustainable building design and energy careers, in VR, for Austin students."),
        dict(t="A new frlq.co", where="Online", w="", st="", link="work",
             d="The site was rebuilt from scratch, and two training apps now run right in the browser: Solar Installer Training and Weatherization Training."),
    ]),
    ("12", "December", None, [
        dict(t="Clean Energy Academy, Fall 2026 graduates", where="New York", w="Willdan Clean Energy Academy", st="NY",
             d="We closed the year cheering on the newest class. The academy has graduated more than 1,800 people since 2020, and we're proud to keep supporting it."),
    ]),
]

Y26_BUILT = [
    ("sustainaball", "work", "sustainaball.jpg", "Sustainaball", "AR soccer about sustainability, made with Austin Energy. Played at ETS26 and the AWE Playground."),
    ("oracle-connected-hub", "featured", "oracle.jpg", "Connected Hub", "Our multi-platform AR app, shown by Oracle's utilities team at Oracle Edge."),
    ("solar-installer-training", "featured", "solar-installer.jpg", "Solar Installer Training", "Solar installation modules that run in a browser, no headset needed."),
    ("weatherization-training", "featured", "weatherization.jpg", "Weatherization Training", "Weatherization practice on the web, used with clean energy trainees."),
]

Y26_LOGOS = ["austin-energy.png", "cps.png", "bge.png", "pepco.png", "comed.png", "peco.png", "ace.png",
             "delmarva.png", "ameren.png", "oracle.png", "vistra.png", "willdan.png", "austin-fc.png", "e4.png"]

CSS += r"""
.y26-hero{padding:84px 0 20px;position:relative;overflow:hidden}
.y26-hero .y26-h1{font-size:clamp(46px,8vw,104px);line-height:.95;margin:0 0 22px;letter-spacing:-.03em}
.y26-hero .y26-h1 em{font-style:normal;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}
.y26-hero .lede{font-size:20px;max-width:640px;color:var(--body)}
.y26-quote{margin:34px 0 0;padding:4px 0 4px 20px;border-left:3px solid var(--purple);max-width:560px}
.y26-quote p{font-family:"Bricolage Grotesque",sans-serif;font-weight:700;font-size:22px;line-height:1.3;color:var(--ink);margin:0 0 6px}
.y26-quote cite{font-style:normal;font-size:14px;color:var(--muted)}
.y26-jump{display:flex;flex-wrap:wrap;gap:8px;margin-top:40px}
.y26-jump a{font-family:"IBM Plex Mono",monospace;font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;text-decoration:none;color:var(--ink);border:1.5px solid var(--line);background:var(--card);padding:7px 13px;border-radius:999px}
.y26-jump a:hover{border-color:var(--purple)}
.y26-month{display:grid;grid-template-columns:220px 1fr;gap:40px;padding:44px 0;border-top:1px solid var(--line);scroll-margin-top:90px}
.y26-when{position:sticky;top:96px;align-self:start}
.y26-num{font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:76px;line-height:.9;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent;font-variant-numeric:tabular-nums}
.y26-when h2{font-size:26px;margin:8px 0 14px}
.y26-when img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:14px;border:1px solid var(--line);display:block}
.y26-list{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.y26-item{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 22px}
.y26-item h3{font-size:19px;margin:0 0 4px}
.y26-item h3 a{color:inherit;text-decoration:none}
.y26-item h3 a:hover{color:var(--purple)}
.y26-meta{font-family:"IBM Plex Mono",monospace;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--blue);margin:0 0 8px}
.y26-meta span{color:var(--muted)}
.y26-item p.d{margin:0;font-size:15.5px;color:var(--body)}
.y26-built{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.y26-built a{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}
.y26-built a:hover{border-color:var(--purple)}
.y26-built img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
.y26-built div{padding:14px 16px 18px}
.y26-built b{display:block;color:var(--ink);font-size:16.5px;margin-bottom:4px}
.y26-built span{font-size:14px;color:var(--body)}
.y26-crew{max-width:720px}
@media (max-width:820px){
  .y26-month{grid-template-columns:1fr;gap:18px;padding:32px 0}
  .y26-when{position:static;display:grid;grid-template-columns:auto 1fr;gap:4px 16px;align-items:end}
  .y26-when img{grid-column:1/-1;aspect-ratio:16/9}
  .y26-when h2{margin:0 0 6px}
  .y26-num{font-size:54px}
  .y26-built{grid-template-columns:1fr 1fr}
}
"""


# Event photos from Jason's / the team's public LinkedIn posts, cropped into assets/y26/.
Y26_PHOTOS = {
    "01": [("tsd-film.jpg", "From E4 Youth's recap film at Texas School for the Deaf")],
    "02": [("career-fest.jpg", "Austin Youth Career Fest"), ("ciaa.jpg", "CIAA Tech Summit with BGE"), ("aesp-annual.jpg", "AESP Annual, San Diego")],
    "03": [("tsd-visit.jpg", "Back at Texas School for the Deaf"), ("comed-expo.jpg", "Pathways to Professions with ComEd"), ("girl-scouts.jpg", "Girl Scouts of Southwest Texas with CPS Energy")],
    "04": [("tsd-journal.jpg", "In the Lonestar Journal"), ("oracle-edge.jpg", "Connected Hub on the big screen at Oracle Edge")],
    "05": [("ets-stage.jpg", "Ines on stage at ETS26"), ("rockville.jpg", "Rockville Science Day with Pepco")],
    "06": [("awe-team.jpg", "The team at Playground 16, AWE USA 2026"), ("awe.jpg", "Sustainaball at the AWE Playground")],
    "07": [("ameren.jpg", "Shawnee Clean Energy Event with Ameren Illinois")],
    "08": [("pepco-stem.jpg", "Pepco STEM Academy, Washington, D.C.")],
    "09": [("portalcam.jpg", "Ines and Kelly with the PortalCam"), ("plant-scan-tower.jpg", "Scanning at a nuclear power plant"),
           ("plant-control-room.jpg", "Inside the control room"), ("climate-week.jpg", "Pathways to Power at NY Climate Week")],
    "10": [("ucf.jpg", "Clean Energy Careers Showcase at UCF"), ("woodson.jpg", "Pepco Design Challenge at H.D. Woodson High School")],
    "11": [("austin-fc.jpg", "Austin FC and Austin Energy with the Boys &amp; Girls Clubs"), ("grillsgiving.jpg", "Kids Zone at CPS Energy's GrillsGiving")],
    "12": [("cea-grads.jpg", "Clean Energy Academy, Fall 2026 graduation")],
}

CSS += r"""
.y26-photos{display:grid;gap:12px;margin-top:14px;grid-template-columns:repeat(var(--n),1fr)}
.y26-photos.n1{grid-template-columns:minmax(0,560px)}
.y26-photos.n4{grid-template-columns:1fr 1fr}
.y26-photos.n4 img{aspect-ratio:4/3}
.y26-photos figure{margin:0}
.y26-photos img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:14px;border:1px solid var(--line);display:block;background:var(--card-2)}
.y26-photos.n1 img{aspect-ratio:auto}
.y26-photos figcaption{font-family:"IBM Plex Mono",monospace;font-size:11.5px;letter-spacing:.04em;color:var(--muted);margin-top:7px;line-height:1.45}
@media (max-width:620px){.y26-photos{grid-template-columns:1fr 1fr}.y26-photos.n1{grid-template-columns:1fr}}
"""


# ---- Our 2026, the story: a tap-through opener above the month-by-month page ----------------
CSS += r"""
.fy{position:relative;height:calc(100dvh - 70px);min-height:540px;background:#0f0a1e;color:#fff;overflow:hidden;user-select:none;-webkit-user-select:none;touch-action:pan-y}
.fy-glow{position:absolute;inset:-20%;background:radial-gradient(40% 40% at 72% 30%,rgba(155,2,255,.36),transparent 70%),radial-gradient(45% 45% at 16% 84%,rgba(32,189,255,.26),transparent 70%);animation:fy-drift 16s ease-in-out infinite alternate;pointer-events:none}
@keyframes fy-drift{to{transform:translate(4%,-3%) scale(1.08)}}
.fy-top{position:absolute;top:0;left:0;right:0;z-index:6;padding:12px 16px 0}
.fy-bars{display:flex;gap:4px}
.fy-bars i{flex:1;height:3px;border-radius:3px;background:rgba(255,255,255,.2);overflow:hidden}
.fy-bars i b{display:block;height:100%;width:0;background:linear-gradient(90deg,#bb5cff,#4fcbff)}
.fy-ctl{display:flex;align-items:center;justify-content:space-between;margin-top:10px}
.fy-tag{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.62)}
.fy-btns{display:flex;gap:6px}
.fy-btns button{width:38px;height:38px;border-radius:50%;border:1px solid rgba(255,255,255,.28);background:rgba(15,10,30,.5);color:#fff;font-size:14px;cursor:pointer;font-family:inherit}
.fy-btns button:hover{border-color:#4fcbff;color:#4fcbff}
.fy-canvas{position:absolute;z-index:3;right:0;top:0;width:54%;height:100%;opacity:0;transition:opacity .5s;cursor:grab;touch-action:none;pointer-events:none}
.fy-canvas.fy-on{opacity:1;pointer-events:auto}
.fy-slide{position:absolute;inset:0;z-index:2;display:grid;grid-template-columns:46% 54%;align-items:center;padding:92px 5vw 64px;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .45s,visibility .45s}
.fy-slide.fy-now{opacity:1;visibility:visible}
.fy-text{pointer-events:auto;max-width:560px}
.fy-media{position:relative;height:100%;display:flex;align-items:center;justify-content:center;min-height:0}
.fy-wide{grid-template-columns:1fr;justify-items:center;text-align:center}
.fy-wide .fy-text{max-width:940px}
.fy-kick{font-family:"IBM Plex Mono",ui-monospace,monospace;font-size:12.5px;letter-spacing:.22em;text-transform:uppercase;color:#4fcbff;margin:0 0 16px}
.fy-h{font-family:"Bricolage Grotesque","Instrument Sans",sans-serif;font-weight:800;font-size:clamp(32px,4.8vw,68px);line-height:1.02;letter-spacing:-.02em;color:#fff;margin:0}
.fy-h em,.fy-big,.fy-trio b{font-style:normal;background:linear-gradient(115deg,#c77bff 10%,#4fcbff 90%);-webkit-background-clip:text;background-clip:text;color:transparent}
.fy-big{font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:clamp(84px,16vw,220px);line-height:.92;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.fy-p{font-size:clamp(16px,1.45vw,20px);color:rgba(255,255,255,.84);margin:18px 0 0;line-height:1.6}
.fy-p b{color:#fff}
.fy-note{margin:16px 0 0;font-size:13.5px;color:rgba(255,255,255,.58)}
.fy-quote{margin:26px auto 0;max-width:620px;font-size:clamp(17px,1.7vw,22px);font-style:italic;color:#fff}
.fy-quote cite{display:block;margin-top:6px;font-style:normal;font-size:13.5px;color:rgba(255,255,255,.6)}
.fy-trio{display:flex;gap:clamp(18px,5vw,70px);justify-content:center;margin-top:26px;flex-wrap:wrap}
.fy-trio b{display:block;font-family:"Bricolage Grotesque",sans-serif;font-weight:800;font-size:clamp(54px,8.5vw,120px);line-height:1;font-variant-numeric:tabular-nums}
.fy-trio span{display:block;max-width:210px;margin:8px auto 0;font-size:14.5px;color:rgba(255,255,255,.8);line-height:1.4}
.fy-badges{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:26px}
.fy-badges span{border:1px solid rgba(187,92,255,.7);border-radius:12px;padding:11px 16px;text-align:left;font-size:13.5px;line-height:1.35;color:rgba(255,255,255,.78);background:rgba(155,2,255,.1)}
.fy-badges b{display:block;color:#fff;font-family:"Bricolage Grotesque",sans-serif;font-size:17px}
.fy-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:22px}
.fy-chips button{border:1px solid rgba(255,255,255,.35);background:transparent;color:#fff;border-radius:99px;padding:8px 18px;font-size:14px;cursor:pointer;font-family:inherit}
.fy-chips button:hover{background:linear-gradient(115deg,#9b02ff,#20bdff);border-color:transparent}
.fy-go{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}
.fy-wide .fy-go{justify-content:center}
.fy-line{display:inline-block;padding:11px 21px;border-radius:999px;border:1px solid rgba(255,255,255,.4);color:#fff;font-weight:600;font-size:15px;text-decoration:none;background:transparent;cursor:pointer;font-family:inherit}
.fy-line:hover{border-color:#4fcbff;color:#4fcbff}
.fy-bot{display:flex;align-items:flex-end;gap:10px;margin-top:24px}
.fy-bot img{width:44px;height:auto;flex:none;animation:fy-float 3.4s ease-in-out infinite}
@keyframes fy-float{50%{transform:translateY(-7px)}}
.fy-bot span{background:#fff;color:#191036;border-radius:16px 16px 16px 4px;padding:10px 15px;font-size:14.5px;line-height:1.45;max-width:340px;text-align:left}
.fy-wide .fy-bot{justify-content:center}
.fy-bot.fy-faze img{width:50px}.fy-bot+.fy-bot{margin-top:12px}
.fy-pols{position:relative;width:min(92%,600px);aspect-ratio:1/1;max-height:100%}
.fy-pols figure{position:absolute;margin:0;background:#fff;padding:8px 8px 6px;border-radius:4px;box-shadow:0 24px 60px rgba(0,0,0,.55)}
.fy-pols img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}
.fy-pols figure.tall img{aspect-ratio:4/5}
.fy-pols figcaption{font:600 12px/1.4 "Instrument Sans",sans-serif;color:#191036;text-align:center;padding-top:5px}
.fy-pols.n1 figure{width:92%;left:4%;top:12%;transform:rotate(-2deg)}
.fy-pols.n2 figure:nth-child(1){width:70%;left:0;top:4%;transform:rotate(-4deg)}
.fy-pols.n2 figure:nth-child(2){width:62%;right:0;bottom:4%;transform:rotate(4deg)}
.fy-pols.n3 figure:nth-child(1){width:54%;left:0;top:0;transform:rotate(-5deg)}
.fy-pols.n3 figure:nth-child(2){width:48%;right:0;top:7%;transform:rotate(4deg)}
.fy-pols.n3 figure:nth-child(3){width:52%;left:24%;bottom:0;transform:rotate(-1deg)}
.fy-pols.n3 figure.tall{width:38%;left:6%}
.fy-now .fy-pols figure{animation:fy-pop .8s cubic-bezier(.2,.9,.3,1.2) both}
.fy-now .fy-pols figure:nth-child(2){animation-delay:.18s}.fy-now .fy-pols figure:nth-child(3){animation-delay:.36s}
@keyframes fy-pop{from{opacity:0;scale:.82;translate:0 40px}}
.fy-strip{display:flex;justify-content:center;gap:16px;margin:0 0 20px}
.fy-strip figure{margin:0;background:#fff;padding:6px 6px 4px;border-radius:3px;box-shadow:0 14px 26px rgba(0,0,0,.5);transform:rotate(-2.5deg)}
.fy-strip figure:nth-child(2){transform:rotate(2deg) translateY(8px)}
.fy-strip img{display:block;height:clamp(90px,17vh,160px);width:auto;max-width:34vw;object-fit:cover}
.fy-strip figcaption{font:600 11.5px/1.5 "Instrument Sans",sans-serif;color:#191036;text-align:center;padding-top:3px}
.fy-poster img{display:block;max-width:96%;max-height:78%;filter:drop-shadow(0 30px 40px rgba(0,0,0,.5))}
.fy-3d .fy-poster{visibility:hidden}
.fy-poster img.fy-shot{border-radius:14px;max-width:80%;filter:none;box-shadow:0 30px 60px rgba(0,0,0,.5)}
.fy-pols.n1 figure.tall{width:70%;left:15%;top:3%}
.fy-apps{display:grid;grid-template-columns:1fr 1fr;gap:14px;width:min(94%,620px)}
.fy-apps a{pointer-events:auto;display:block;border-radius:14px;overflow:hidden;background:#191131;border:1px solid rgba(255,255,255,.16);color:#fff;text-decoration:none;box-shadow:0 22px 50px rgba(0,0,0,.5)}
.fy-apps a:hover{border-color:#4fcbff}
.fy-apps img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}
.fy-apps b{display:block;padding:11px 14px 2px;font-family:"Bricolage Grotesque",sans-serif;font-size:17px}
.fy-apps span{display:block;padding:0 14px 13px;font-size:13px;color:#4fcbff}
.fy-faces{display:flex;justify-content:center;flex-wrap:wrap;gap:16px;margin-top:28px}
.fy-faces figure{margin:0;width:96px}
.fy-faces img,.fy-faces .av{width:84px;height:84px;border-radius:50%;object-fit:cover;border:2px solid #bb5cff;display:block;margin:0 auto}
.fy-faces figcaption{font-size:12.5px;color:rgba(255,255,255,.8);margin-top:6px;line-height:1.3}
.fy-now .fy-text>*{animation:fy-up .7s ease both}
.fy-now .fy-text>*:nth-child(2){animation-delay:.12s}.fy-now .fy-text>*:nth-child(3){animation-delay:.26s}
.fy-now .fy-text>*:nth-child(4){animation-delay:.4s}.fy-now .fy-text>*:nth-child(5){animation-delay:.54s}
@keyframes fy-up{from{opacity:0;transform:translateY(28px)}}
.fy-hint{position:absolute;z-index:4;right:27%;bottom:46px;transform:translateX(50%);font-family:"IBM Plex Mono",monospace;font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.6);border:1px solid rgba(255,255,255,.25);border-radius:99px;padding:6px 14px;white-space:nowrap;display:none;pointer-events:none}
.fy-canvas.fy-on~.fy-hint{display:block}
.fy-zoom{position:absolute;z-index:5;right:22px;bottom:70px;display:none;flex-direction:column;gap:8px}
.fy-canvas.fy-on~.fy-zoom{display:flex}
.fy-zoom button{width:42px;height:42px;border-radius:50%;border:1px solid rgba(255,255,255,.45);background:rgba(15,10,30,.6);color:#fff;font-size:22px;line-height:1;cursor:pointer;font-family:inherit}
.fy-zoom button:hover{border-color:#4fcbff;color:#4fcbff}
.fy.fy-lock{touch-action:none}
.fy-buddy{position:absolute;z-index:4;left:39%;bottom:26px;width:190px;height:270px;opacity:0;transform:translateY(40px);transition:opacity .45s,transform .45s cubic-bezier(.2,1.4,.4,1);pointer-events:none;cursor:pointer;touch-action:none}
.fy-buddy.fy-in{opacity:1;transform:none;pointer-events:auto}
.fy-buddy.fy-cover{left:auto;right:40%;bottom:7%;width:260px;height:370px}
.fy-buddy.fy-side{left:4%}
.fy-buddy.fy-walk{animation:fy-walk 3.4s linear both}
@keyframes fy-walk{from{left:-200px}to{left:39%}}
@media(max-width:820px){.fy-buddy,.fy-buddy.fy-cover,.fy-buddy.fy-side{left:auto;right:4px;bottom:auto;top:calc(56px + 42% - 150px);width:105px;height:150px}
 @keyframes fy-walk{from{right:100%}to{right:4px}}}
.fy-tap.fy-tap-end{pointer-events:auto;cursor:pointer;left:50%;right:auto;transform:translateX(-50%);background:#fff;color:#191036;font-weight:700;padding:11px 20px;border-radius:999px;bottom:12px;white-space:nowrap;box-shadow:0 8px 22px rgba(0,0,0,.35);width:auto}
.fy-tap.fy-tap-end::after{content:" \2193"}
.fy-tap{position:absolute;z-index:5;bottom:18px;left:0;right:0;text-align:center;font-family:"IBM Plex Mono",monospace;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:rgba(255,255,255,.5);pointer-events:none}
@media(max-width:820px){
 .fy-slide{grid-template-columns:1fr;grid-template-rows:42% 1fr;align-items:start;padding:80px 20px 50px}
 .fy-slide .fy-media{order:-1}
 .fy-slide[data-bot]:not(.fy-wide) .fy-text{grid-row:2}
 .fy-wide{grid-template-rows:1fr;align-items:center}
 .fy-canvas{width:100%;height:42%;top:56px}
 .fy-canvas.fy-on~.fy-hint{display:none}
 .fy-zoom{right:10px;bottom:auto;top:calc(42% - 40px)}
 .fy-pols{height:100%;width:auto;max-width:100%}
 .fy-p{font-size:15px;line-height:1.5;margin-top:12px}
 .fy-bot{margin-top:14px}.fy-bot span{font-size:13px;padding:8px 12px}.fy-bot img{width:34px}
 .fy-badges{gap:7px;margin-top:16px}.fy-badges span{padding:8px 11px;font-size:12px}.fy-badges b{font-size:14.5px}
 .fy-strip img{height:74px}.fy-strip{margin-bottom:12px}
 .fy-faces{gap:8px;margin-top:16px}.fy-faces figure{width:74px}.fy-faces img,.fy-faces .av{width:58px;height:58px}.fy-faces figcaption{font-size:11px}
 .fy-trio{gap:14px 22px;margin-top:16px}.fy-trio span{font-size:13px;max-width:150px}
 .fy-quote{margin-top:16px}
 .fy-apps{width:100%;gap:8px}.fy-apps b{font-size:14px;padding:8px 10px 1px}.fy-apps span{padding:0 10px 9px;font-size:12px}
}
@media(prefers-reduced-motion:reduce){.fy *{animation:none!important}}
"""

FY_JS = r"""
(function(){
var stage = document.querySelector('.fy'); if (!stage) return;
var slides = [].slice.call(stage.querySelectorAll('.fy-slide'));
var barsBox = stage.querySelector('.fy-bars');
barsBox.innerHTML = slides.map(function(){ return '<i><b></b></i>'; }).join('');
var bars = [].slice.call(barsBox.children);
var canvas = stage.querySelector('.fy-canvas');
var splatC = stage.querySelector('.fy-splatc'), splat = null, splatAsked = false;
var tap = stage.querySelector('.fy-tap');
var DUR = 10000, at = -1, spent = 0, last = 0, held = false, paused = false, inView = true, stay = false, bot = null;

function fit(){ var top = stage.offsetTop; if (top < 200) stage.style.height = Math.max(540, innerHeight - top) + 'px'; }
fit(); addEventListener('resize', fit);

function count(el){
  var n = parseInt(el.dataset.n, 10), suf = el.dataset.suf || '', t0 = performance.now();
  (function step(t){ var p = Math.min(1, (t - t0) / 1300), e = 1 - Math.pow(1 - p, 3);
    el.textContent = Math.round(n * e).toLocaleString('en-US') + suf; if (p < 1) requestAnimationFrame(step); })(t0);
}
var cfg = window.FY_3D || {src: {}, faces: {}};
function guide(){
  if (bot || !window.FroliqStage) return bot;
  try {
    var src = {}, k;
    for (k in cfg.src) src[k] = cfg.src[k];
    for (k in (cfg.b64 || {})) { var s = atob(cfg.b64[k]), a = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); src[k] = a.buffer; }
    cfg.all = src;
    bot = window.FroliqStage(canvas, src, cfg.faces, function(ready){
      canvas.classList.toggle('fy-on', ready);
      if (slides[at]) slides[at].classList.toggle('fy-3d', ready);
    });
  } catch (e) { bot = null; }
  return bot;
}
function scan(s){
  if (splat || splatAsked || !cfg.splatJs) return;
  splatAsked = true;
  var el = document.createElement('script'); el.src = cfg.splatJs;
  el.onload = function(){
    try { splat = window.FroliqSplat(splatC, cfg.splat, function(ok){
      if (!ok) return;
      var now = slides[at];
      if (now && now.hasAttribute('data-splat')) { splat.show(true); splatC.classList.add('fy-on'); now.classList.add('fy-3d'); }
    }); } catch (e) { splat = null; }
  };
  document.head.appendChild(el);
}
var buddyC = stage.querySelector('.fy-buddy'), buddy = null, buddyReady = false, buddyWant = null, MOVES = ['cheer', 'happy', 'talk', 'secret', 'oops'];
function faze(move){
  buddyWant = move;
  buddyC.className = 'fy-buddy';
  if (!move || !window.FroliqStage || !cfg.all || !cfg.all.faze) return;
  if (!buddy) { try { buddy = window.FroliqStage(buddyC, {faze: cfg.all.faze}, cfg.faces, function(ok){ if (ok && !buddyReady) { buddyReady = true; if (buddyWant) faze(buddyWant); } }, true); buddy.show('faze'); } catch (e) { buddy = null; } }
  if (!buddy || !buddyReady) return;
  void buddyC.offsetWidth;
  buddyC.classList.add('fy-in');
  if (slides[at].getAttribute('data-key') === 'cover') buddyC.classList.add('fy-cover');
  if (slides[at].classList.contains('fy-wide')) buddyC.classList.add('fy-side');
  if (move === 'walk') {
    buddyC.classList.add('fy-walk'); buddy.act('walk'); buddy.look(1.5, 3200);
    var here = at; setTimeout(function(){ if (at === here && buddyWant === 'walk') buddy.act('cheer'); }, 3300);
  } else buddy.act(move);
}
function show(n){
  n = Math.max(0, Math.min(slides.length - 1, n));
  if (n === at) return;
  at = n; spent = 0; stay = false;
  slides.forEach(function(s, k){ s.classList.toggle('fy-now', k === n); });
  bars.forEach(function(b, k){ b.firstChild.style.width = k < n ? '100%' : '0'; });
  var s = slides[n];
  [].forEach.call(s.querySelectorAll('[data-n]'), count);
  var name = s.getAttribute('data-bot'), want = !!name && !!guide() && !!cfg.all[name];
  canvas.classList.remove('fy-on');
  slides.forEach(function(x){ x.classList.remove('fy-3d'); });
  if (bot) bot.show(want ? name : null);
  guide(); faze(s.getAttribute('data-faze'));
  var sp = s.hasAttribute('data-splat');
  splatC.classList.remove('fy-on'); if (splat) splat.show(false);
  if (sp) { scan(s); if (splat && splat.ready) { splat.show(true); splatC.classList.add('fy-on'); s.classList.add('fy-3d'); } }
  var end = n === slides.length - 1;
  tap.textContent = end ? 'Scroll down for the whole year' : 'Tap to continue';
  tap.classList.toggle('fy-tap-end', end);
  stage.classList.toggle('fy-lock', !end);   // until the last card, scrolling turns the cards instead of leaving the story
}
function tick(t){
  var dt = last ? t - last : 0; last = t;
  if (!held && !paused && !stay && inView && !document.hidden && at < slides.length - 1 && stage.offsetParent) {
    spent += dt;
    bars[at].firstChild.style.width = Math.min(100, spent / DUR * 100) + '%';
    if (spent >= DUR) show(at + 1);
  }
  requestAnimationFrame(tick);
}
if (window.IntersectionObserver) new IntersectionObserver(function(es){ inView = es[0].isIntersecting; }, {threshold: .6}).observe(stage);

var px = 0, py = 0, moved = false, onCanvas = false;
stage.addEventListener('pointerdown', function(e){ px = e.clientX; py = e.clientY; moved = false; held = true; onCanvas = e.target === canvas || e.target === splatC || e.target === buddyC; });
canvas.addEventListener('wheel', function(){ stay = true; }, {passive: true});
splatC.addEventListener('wheel', function(){ stay = true; }, {passive: true});
stage.addEventListener('pointermove', function(e){ if (Math.abs(e.clientX - px) + Math.abs(e.clientY - py) > 10) { moved = true; if (held && onCanvas) stay = true; } });
addEventListener('pointerup', function(e){
  if (!held) return; held = false;
  var dx = e.clientX - px, dy = e.clientY - py;
  if (!onCanvas && Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) show(at + (dx < 0 ? 1 : -1));
  else if (!onCanvas && e.pointerType === 'touch' && stage.classList.contains('fy-lock') && scrollY < 40
           && Math.abs(dy) > 50 && Math.abs(dy) > Math.abs(dx) * 1.4) { moved = true; show(at + (dy < 0 ? 1 : -1)); }
});
addEventListener('pointercancel', function(){ held = false; });
var wheelAt = 0, wheelSum = 0;
stage.addEventListener('wheel', function(e){
  if (e.target.classList && e.target.classList.contains('fy-canvas')) return;   // over a model the wheel zooms it
  if (Math.abs(e.deltaY) < Math.abs(e.deltaX)) return;
  var locked = stage.classList.contains('fy-lock'), back = !locked && e.deltaY < 0 && scrollY <= 0;
  if (!(locked && scrollY < 40) && !back) return;
  e.preventDefault();
  var t = performance.now(); if (t - wheelAt > 700) wheelSum = 0;
  wheelSum += e.deltaY;
  if (t - wheelAt > 550 && Math.abs(wheelSum) > 40) { wheelAt = t; var d = wheelSum > 0 ? 1 : -1; wheelSum = 0; show(at + d); }
}, {passive: false});
tap.addEventListener('click', function(e){
  if (!tap.classList.contains('fy-tap-end')) return;
  e.stopPropagation(); scrollTo({top: stage.getBoundingClientRect().bottom + scrollY - 70, behavior: 'smooth'});
});
stage.addEventListener('click', function(e){
  if (e.target === buddyC) { if (!moved && buddy) { stay = true; buddy.act(MOVES[Math.floor(Math.random() * MOVES.length)]); buddy.act('face'); } return; }
  if (moved || e.target.closest('a,button')) return;
  var r = stage.getBoundingClientRect();
  show(at + ((e.clientX - r.left) < r.width * .25 ? -1 : 1));
});
addEventListener('keydown', function(e){
  if (!inView || !stage.offsetParent) return;
  if (e.key === 'ArrowRight' || e.key === ' ') { e.preventDefault(); show(at + 1); }
  if (e.key === 'ArrowLeft') show(at - 1);
});
stage.querySelector('.fy-pause').addEventListener('click', function(e){ paused = !paused; e.currentTarget.textContent = paused ? '\u25B6' : '\u275A\u275A'; e.currentTarget.setAttribute('aria-label', paused ? 'Play' : 'Pause'); });
stage.querySelector('.fy-prev').addEventListener('click', function(){ show(at - 1); });
stage.querySelector('.fy-next').addEventListener('click', function(){ show(at + 1); });
[].forEach.call(stage.querySelectorAll('.fy-replay'), function(b){ b.addEventListener('click', function(){ show(0); }); });
[].forEach.call(stage.querySelectorAll('[data-act]'), function(b){ b.addEventListener('click', function(){ stay = true; if (splatC.classList.contains('fy-on')) { if (splat) splat.act(b.dataset.act); } else if (bot) bot.act(b.dataset.act); }); });
show(0); requestAnimationFrame(tick);
})();
"""


def _y26_story(inline, n_events, n_states, n_partners):
    P = lambda f: img_src("y26", f, inline)

    def bot(line, who="bot"):
        if who == "faze":
            return f'<div class="fy-bot fy-faze"><span>{line}</span></div>'
        return f'<div class="fy-bot fy-{who}"><img src="{P(who + ".png")}" alt=""><span>{line}</span></div>'

    def say(line):
        return f'<div class="fy-bot"><span>{line}</span></div>'

    def pols(*shots):
        figs = "".join(f'<figure{" class=tall" if tall else ""}><img src="{P(f)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>'
                       for f, cap, tall in shots)
        return f'<div class="fy-media"><div class="fy-pols n{len(shots)}">{figs}</div></div>'

    def strip(*shots):
        return '<div class="fy-strip">' + "".join(
            f'<figure><img src="{P(f)}" alt="{cap}"><figcaption>{cap}</figcaption></figure>' for f, cap in shots) + '</div>'

    apps = "".join(
        f'<a href="{href("project-" + slug, inline)}"><img src="{img_src(folder, fname, inline)}" alt="{title}">'
        f'<b>{title}</b><span>Play it in your browser →</span></a>'
        for slug, folder, fname, title, _ in Y26_BUILT if slug in ("solar-installer-training", "weatherization-training"))
    crew = [m for m in TEAM if m["slug"] in ("anthony-cole", "brandon-francis", "benito-ramirez", "ines-said", "kelly-zhang", "mark-ishac")]
    faces = "".join(f'<figure>{avatar(m, inline)}<figcaption>{m["name"]}</figcaption></figure>' for m in crew)
    face_files = ["faze-happy.png", "faze-blink.png", "faze-excited.png", "faze-love.png", "faze-cool.png", "faze-surprised.png"]
    cfg = {"faces": {"assistant": [P(f) for f in face_files], "faze": [P(f) for f in face_files]}}
    if inline:
        # the page carries the two small characters itself; the plant and the turbine stay as pictures
        cfg["src"] = {}
        cfg["b64"] = {n: base64.b64encode(open(os.path.join(ASSETS, "y26", n + ".glb"), "rb").read()).decode()
                      for n in ("assistant", "faze")}
        three = (f'<script>window.FY_3D={json.dumps(cfg)};</script>'
                 f'<script>{open(os.path.join(ASSETS, "y26", "story3d.js"), encoding="utf-8").read()}</script>')
    else:
        cfg["src"] = {n: f"/assets/y26/{n}.glb" for n in ("assistant", "faze", "turbine", "plant")}
        cfg["splat"] = "/assets/y26/control-room.spz"
        cfg["splatJs"] = "/assets/y26/splat3d.js"
        three = f'<script>window.FY_3D={json.dumps(cfg)};</script><script src="/assets/y26/story3d.js"></script>'
    return f"""
<section class="fy" aria-label="Our 2026, the story">
<div class="fy-glow"></div>
<div class="fy-top"><div class="fy-bars"></div>
  <div class="fy-ctl"><span class="fy-tag">Froliq · Our 2026</span>
  <div class="fy-btns"><button class="fy-prev" aria-label="Back">←</button><button class="fy-pause" aria-label="Pause">❚❚</button><button class="fy-replay" aria-label="Start again">↺</button><button class="fy-next" aria-label="Next">→</button></div></div></div>
<canvas class="fy-canvas"></canvas>
<canvas class="fy-canvas fy-splatc"></canvas>
<canvas class="fy-buddy" aria-hidden="true"></canvas>
<div class="fy-hint">Drag to turn · scroll or pinch to zoom</div>
<div class="fy-zoom"><button data-act="zoomin" aria-label="Zoom in">+</button><button data-act="zoomout" aria-label="Zoom out">−</button></div>

<div class="fy-slide fy-now" data-key="cover" data-faze="happy" data-bot="assistant">
  <div class="fy-text"><p class="fy-kick">Froliq · Our year together</p>
  <h1 class="fy-h">Our <em>2026</em>,<br>on the road</h1>
  <p class="fy-p">Classrooms, career fairs, utility headquarters and a soccer pitch made of light. Tap to step inside the year.</p>
  {say("Hi! I'm the assistant from our Vistra plant tour. I'll walk you through. Tap anywhere to keep going.")}
  {bot("And I'm Faze, from our energy mini-games. I'll pop in too.", "faze")}</div>
</div>

<div class="fy-slide fy-wide" data-key="numbers" data-faze="cheer">
  <div class="fy-text"><p class="fy-kick">The year in numbers</p>
  <h2 class="fy-h">Where the <em>headsets</em> went</h2>
  <div class="fy-trio"><div><b data-n="{n_events}">{n_events}</b><span>events and demo days</span></div>
  <div><b data-n="{n_states}">{n_states}</b><span>states, plus Washington, D.C.</span></div>
  <div><b data-n="{n_partners}">{n_partners}</b><span>partners alongside us</span></div></div>
  <blockquote class="fy-quote">“2026 is all about spreading and amplifying impact!”<cite>Jason Rodriguez, CEO &amp; Co-Founder, in January</cite></blockquote></div>
</div>

<div class="fy-slide" data-key="vistra" data-bot="assistant">
  <div class="fy-text"><p class="fy-kick">January · Dallas, TX</p>
  <h2 class="fy-h">It started at <em>Vistra HQ</em></h2>
  <p class="fy-p">Our first in-person demo with one of our newest partners. Mark, Ines and Kelly walked Vistra's team through the work in headset.</p>
  <div class="fy-chips"><button data-act="wave">Wave</button><button data-act="nod">Nod</button><button data-act="face">New face</button><button data-act="spin">Spin</button></div>
  <p class="fy-note">This is the assistant who guides our Vistra plant tour. Drag to turn.</p></div>
</div>

<div class="fy-slide" data-key="plant" data-bot="plant">
  <div class="fy-text"><p class="fy-kick">Vistra · Midlothian, TX</p>
  <h2 class="fy-h">A power plant you can <em>turn in your hand</em></h2>
  <p class="fy-p">For the tour, we turned a 3D scan of Vistra's Midlothian combined-cycle plant into a model light enough for a headset. This is the plant, seen from above. Zoom in and look around.</p>
  <div class="fy-go"><a class="fy-line" href="{href("project-vistra-midlothian", inline)}">See the plant tour</a></div></div>
  <div class="fy-media fy-poster"><img src="{P("plant-poster.png")}" alt="The Midlothian plant model seen from above"></div>
</div>

<div class="fy-slide" data-key="turbine" data-bot="turbine">
  <div class="fy-text"><p class="fy-kick">Inside the tour</p>
  <h2 class="fy-h">Into the <em>gas turbine</em></h2>
  <p class="fy-p">Almost nobody gets to walk into the gas turbine room, the heart of the whole plant. So we opened it up in VR, cut it in half, and let you look inside.</p>
  <div class="fy-chips"><button data-act="spin">Spin it</button></div></div>
  <div class="fy-media fy-poster"><img src="{P("turbine-poster.png")}" alt="The gas turbine model, cut open"></div>
</div>

<div class="fy-slide" data-key="tsd" data-faze="happy">
  <div class="fy-text"><p class="fy-kick">January to April · Austin, TX</p>
  <h2 class="fy-h">Texas School for the <em>Deaf</em></h2>
  <p class="fy-p">With Austin Energy's EVs for Schools team. First the middle schoolers, then back in the spring for the high schoolers: EV demos outside, an EV driving simulation and floor soccer inside. E4 Youth made the recap film, and the school's Lonestar Journal wrote about it.</p>
  {bot("A very bright group of students.", "faze")}</div>
  {pols(("tsd-visit.jpg", "Back on campus, with the high schoolers", False), ("tsd-film.jpg", "From E4 Youth's recap film", False), ("tsd-journal.jpg", "In the Lonestar Journal", True))}
</div>

<div class="fy-slide" data-key="spring" data-faze="walk">
  <div class="fy-text"><p class="fy-kick">February and March</p>
  <h2 class="fy-h">San Diego, Baltimore, <em>Romeoville</em></h2>
  <p class="fy-p">The show floor at AESP Annual. The CIAA Tech Summit with BGE. ComEd's Pathways to Professions expo. And a patch program day with the Girl Scouts and CPS Energy in San Antonio.</p>
  {bot("Mark brought the beach to the booth in San Diego.")}</div>
  {pols(("ciaa.jpg", "CIAA Tech Summit, Baltimore", False), ("aesp-annual.jpg", "AESP Annual, San Diego", False), ("comed-expo.jpg", "Romeoville, Illinois", False))}
</div>

<div class="fy-slide" data-key="oracle">
  <div class="fy-text"><p class="fy-kick">April</p>
  <h2 class="fy-h">On show at <em>Oracle Edge</em></h2>
  <p class="fy-p">Oracle's utilities team demoed our multi-platform Connected Hub AR app in the industry solutions showcase. Built by Ines and Kelly.</p>
  <div class="fy-go"><a class="fy-line" href="{href("project-oracle-connected-hub", inline)}">See the Connected Hub</a></div></div>
  {pols(("oracle-edge.jpg", "Connected Hub at Oracle Edge", False))}
</div>

<div class="fy-slide" data-key="ets" data-faze="talk">
  <div class="fy-text"><p class="fy-kick">May · ETS26, San Antonio, TX</p>
  <h2 class="fy-h">On stage at <em>ETS</em></h2>
  <p class="fy-p">Ines presented her photogrammetry work with Froliq on stage. On the floor, attendees played Sustainaball, and the whole remote team finally met in person. Jason moderated the digital twin panel with VIA, Esri and NYPA.</p></div>
  {pols(("ets-stage.jpg", "Ines on stage at ETS26", True))}
</div>

<div class="fy-slide" data-key="awe" data-faze="cheer">
  <div class="fy-text"><p class="fy-kick">June 15 to 18 · Long Beach, CA</p>
  <h2 class="fy-h">Our first <em>AWE Playground</em></h2>
  <p class="fy-p">We took Sustainaball to AWE USA 2026, at Playground 16. It is a soccer pitch made of light: your body is the controller, you score the sustainaballs and dodge the carbon-heavy unsustainaballs. Built with Austin Energy by Ines and Kelly. Mark brought it into the real world.</p>
  <div class="fy-go"><a class="fy-line" href="{href("project-sustainaball", inline)}">See Sustainaball</a></div>
  {bot("I never dodge a sustainaball.", "faze")}</div>
  {pols(("awe-team.jpg", "The team at Playground 16", False), ("awe.jpg", "Sustainaball at AWE USA 2026", False))}
</div>

<div class="fy-slide fy-wide" data-key="summer">
  <div class="fy-text">{strip(("pepco-stem.jpg", "Pepco STEM Academy"), ("ameren.jpg", "Shawnee Clean Energy Event"))}
  <p class="fy-kick">June to August</p>
  <h2 class="fy-h">A summer of <em>first headsets</em></h2>
  <div class="fy-trio"><div><b data-n="200">200</b><span>high school students at ACE-Celerate with Atlantic City Electric</span></div>
  <div><b data-n="100">100</b><span>high school students at Pepco STEM Academy in Washington, D.C.</span></div>
  <div><b data-n="20">20</b><span>green career interns at CPS Energy in San Antonio</span></div></div></div>
</div>

<div class="fy-slide" data-key="scan" data-faze="secret">
  <div class="fy-text"><p class="fy-kick">September</p>
  <h2 class="fy-h">We scanned a <em>nuclear power plant</em></h2>
  <p class="fy-p">A PortalCam joined the kit, and scans that used to take days now take minutes. Then it went to work: Ines scanned a working nuclear power plant in 3D, from the cooling tower to the control room.</p></div>
  {pols(("plant-scan-tower.jpg", "At the cooling tower", True), ("plant-control-room.jpg", "The control room", False), ("portalcam.jpg", "Ines and Kelly with the PortalCam", False))}
</div>

<div class="fy-slide" data-key="splat" data-splat>
  <div class="fy-text"><p class="fy-kick">Gaussian splats</p>
  <h2 class="fy-h">A control room, <em>kept as light</em></h2>
  <p class="fy-p">This is one of those scans: a real control room, captured in a few minutes of walking and rebuilt from millions of soft points of light. We lifted the ceiling off so you can look in.</p></div>
  <div class="fy-media fy-poster"><img class="fy-shot" src="{P("plant-control-room.jpg")}" alt="The control room"></div>
</div>

<div class="fy-slide" data-key="fall">
  <div class="fy-text"><p class="fy-kick">September to November</p>
  <h2 class="fy-h">A very busy <em>fall</em></h2>
  <p class="fy-p">Pathways to Power at New York Climate Week. Solar, EV, drone and weatherization apps at the University of Central Florida. Pepco's Design Challenge at H.D. Woodson High School. Careers in Energy Week with Delmarva Power in Delaware.</p></div>
  {pols(("ucf.jpg", "University of Central Florida", False), ("woodson.jpg", "H.D. Woodson High School", False), ("climate-week.jpg", "New York Climate Week", False))}
</div>

<div class="fy-slide" data-key="austinfc" data-faze="cheer">
  <div class="fy-text"><p class="fy-kick">November · Austin, TX</p>
  <h2 class="fy-h"><em>Austin FC</em> × Austin Energy</h2>
  <p class="fy-p">We teamed up with Austin FC, Austin Energy and the Boys &amp; Girls Clubs of the Austin Area to show Austin students electrification, sustainable building design and energy careers in VR.</p>
  {bot("Soccer and clean energy. My kind of match.", "faze")}</div>
  {pols(("austin-fc.jpg", "With Austin FC and Austin Energy", False), ("grillsgiving.jpg", "GrillsGiving Kids Zone, San Antonio", False))}
</div>

<div class="fy-slide" data-key="web">
  <div class="fy-text"><p class="fy-kick">November · frlq.co</p>
  <h2 class="fy-h">Training that runs in a <em>browser</em></h2>
  <p class="fy-p">We rebuilt the site from scratch, and two of our training apps now run right in the browser. No headset needed. Try one.</p></div>
  <div class="fy-media"><div class="fy-apps">{apps}</div></div>
</div>

<div class="fy-slide fy-wide" data-key="academy" data-faze="cheer">
  <div class="fy-text"><p class="fy-kick">December · New York</p>
  <div class="fy-big" data-n="1800" data-suf="+">1,800+</div>
  <h2 class="fy-h">Clean Energy Academy <em>graduates</em> since 2020</h2>
  <p class="fy-p">We closed the year cheering on the Fall 2026 class. And in Texas, we joined EcoRise's Texas Green Careers Academy team, helping reach <b>12,000 students</b> over two years.</p>
  {bot("Congratulations, class of 2026!", "faze")}</div>
</div>

<div class="fy-slide fy-wide" data-key="crew" data-faze="happy">
  <div class="fy-text"><p class="fy-kick">The crew</p>
  <h2 class="fy-h">The people who <em>packed the headsets</em></h2>
  <p class="fy-p">Anthony and Brandon ran demos in almost every city, with Benito on the road beside them. Ines, Kelly and Mark built what students played.</p>
  <div class="fy-faces">{faces}</div></div>
</div>

<div class="fy-slide" data-key="end" data-bot="faze">
  <div class="fy-text"><p class="fy-kick">Thank you</p>
  <h2 class="fy-h">See you in <em>2027</em></h2>
  <p class="fy-p">Planning a career day, a community event or a training program? Tell us where, and we'll bring the headsets.</p>
  <div class="fy-go"><a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a><button class="fy-line fy-replay">Watch again</button></div>
  <div class="fy-chips"><button data-act="cheer">Cheer</button><button data-act="talk">Talk</button><button data-act="face">New face</button></div>
  {say("Scroll down for the whole year, month by month.")}</div>
</div>
<div class="fy-tap">Tap to continue</div>
</section>
{three}
<script>{FY_JS}</script>"""


def page_year_2026(inline):
    events = [e for _, _, _, items in Y26 for e in items if e.get("ev")]
    states = {e["st"] for _, _, _, items in Y26 for e in items if e["st"] and e["st"] != "DC"}
    partners = set()
    for _, _, _, items in Y26:
        for e in items:
            partners.update(p.strip().replace(" EVs for Schools", "").replace("Willdan ", "") for p in e["w"].split("·")
                            if p.strip() and p.strip() not in ("Zpryme", "XGRIDS"))
    jump = "".join(f'<a href="#m{num}">{name[:3]}</a>' for num, name, _, _ in Y26)
    months = []
    for num, name, img, items in Y26:
        pic = (f'<img src="{img_src(img[0], img[1], inline)}" alt="{img[2]}" loading="lazy">' if img else "")
        lis = []
        for e in items:
            title = (f'<a href="{href(e["link"], inline)}">{e["t"]} →</a>' if e.get("link") else e["t"])
            meta = " <span>·</span> ".join(x for x in (e["where"], e["w"]) if x)
            lis.append(f'<li class="y26-item"><h3>{title}</h3><p class="y26-meta">{meta}</p><p class="d">{e["d"]}</p></li>')
        ph = Y26_PHOTOS.get(num, [])
        shots = (f'<div class="y26-photos n{len(ph)}" style="--n:{len(ph)}">' + "".join(
            f'<figure><img src="{img_src("y26", f, inline)}" alt="{cap}" loading="lazy"><figcaption>{cap}</figcaption></figure>'
            for f, cap in ph) + '</div>') if ph else ""
        months.append(f'<div class="y26-month" id="m{num}"><div class="y26-when"><div class="y26-num">{num}</div>'
                      f'<h2>{name}</h2>{pic}</div><div><ul class="y26-list">{"".join(lis)}</ul>{shots}</div></div>')
    built = "".join(
        f'<a href="{href("project-" + slug, inline)}"><img src="{img_src(folder, fname, inline)}" alt="{title}" loading="lazy">'
        f'<div><b>{title}</b><span>{blurb}</span></div></a>'
        for slug, folder, fname, title, blurb in Y26_BUILT)
    crew = [m for m in TEAM if m["slug"] in ("anthony-cole", "brandon-francis", "benito-ramirez", "ines-said", "kelly-zhang", "mark-ishac")]
    minis = "".join(
        f'<a class="member" href="{href("team-" + m["slug"], inline)}">{avatar(m, inline)}'
        f'<span><b>{m["name"]}</b><span>{m["role"]}</span></span></a>' for m in crew)
    body = f"""
{_y26_story(inline, len(events), len(states), len(partners))}
<header class="y26-hero" id="whole-year"><div class="wrap">
  <p class="eyebrow">The whole year</p>
  <h2 class="y26-h1">Month <em>by month</em>.</h2>
  <p class="lede">Classrooms, career fairs, utility headquarters and a soccer pitch made of light. Here is where the headsets went this year, month by month.</p>
  <blockquote class="y26-quote"><p>“2026 is all about spreading and amplifying impact!”</p>
  <cite>Jason Rodriguez, CEO &amp; Co-Founder, in January</cite></blockquote>
  <div class="stats">
    <div class="stat"><b>{len(events)}</b><span>events and demo days</span></div>
    <div class="stat"><b>{len(states)} + D.C.</b><span>states we showed up in</span></div>
    <div class="stat"><b>{len(partners)}</b><span>partners alongside us</span></div>
    <div class="stat"><b>2</b><span>training apps now playable on the web</span></div>
  </div>
  <div class="y26-jump">{jump}</div>
</div></header>
<section style="padding-top:36px"><div class="wrap">{"".join(months)}</div></section>
<section><div class="wrap">
  <div class="sec-head"><p class="eyebrow">What traveled with us</p><h2>The work people got their hands on.</h2></div>
  <div class="y26-built">{built}</div>
</div></section>
<section><div class="wrap">
  <div class="sec-head"><p class="eyebrow">The crew</p><h2>The people who packed the headsets.</h2>
  <p>Anthony and Brandon ran demos in almost every city on this page, with Benito on the road beside them. Ines, Kelly and Mark built what students played. Our friends at E4 Youth were there for many of these days too, often behind the camera.</p></div>
  <div class="team-mini y26-crew">{minis}</div>
</div></section>
{logo_strip(inline, label="Some of the partners who made 2026", logos=Y26_LOGOS)}
<section><div class="wrap"><div class="cta"><h2>See you in 2027.</h2>
  <p>Planning a career day, a community event or a training program? Tell us where, and we'll bring the headsets.</p>
  <a class="btn btn-grad" href="{contact_href(inline)}">Request a demo</a></div></div></section>"""
    return shell("Our 2026 | Froliq Year in Review", body, "news", inline, og_image=f"{SITE_URL}/assets/y26/share-2026.jpg",
                 desc="Froliq's 2026, month by month: VR and AR demo days with utilities, schools and communities across the U.S., AWE Playground, Oracle Edge, and training apps on the web.",
                 path="year-2026")


def all_pages():
    """{page_key: html_fn(inline)} for every page on the site."""
    pages = {
        "index": page_index, "work": page_work,
        "services": page_services, "team": page_team, "news": page_news,
        "about": page_about, "contact": page_contact, "membership": page_membership, "thanks": page_thanks,
        "year-2026": page_year_2026,
    }
    for p in PROJECTS:
        pages[f"project-{p['slug']}"] = (lambda inline, p=p: page_project(p, inline))
    for m in TEAM:
        pages[f"team-{m['slug']}"] = (lambda inline, m=m: page_member(m, inline))
    for a in NEWS:
        pages[f"news-{a['slug']}"] = (lambda inline, a=a: page_article(a, inline))
    return pages


def extract_body(html):
    start = html.index('</nav>') + len('</nav>')
    end = html.index('<footer>')
    return html[start:end]


def build_preview(pages):
    sections = []
    for key, fn in pages.items():
        body = extract_body(fn(True))
        sections.append(f'<div class="route" id="route-{key}" hidden>{body}</div>')
    router = """
<script>
(function(){
  function route(){
    var h = location.hash.replace(/^#\\/?/, '');
    var target = document.getElementById('route-' + (h || 'index')) || document.getElementById('route-index');
    document.querySelectorAll('.route').forEach(function(el){ el.hidden = true; });
    target.hidden = false;
    document.querySelectorAll('.nav a.lnk').forEach(function(a){
      a.classList.toggle('on', a.getAttribute('href') === '#/' + h);
    });
    window.scrollTo(0, 0);
  }
  addEventListener('hashchange', route);
  route();
})();
</script>"""
    html = shell("Froliq | VR & AR Training for Energy and Utilities",
                 "\n".join(sections) + router, None, inline=True)

    # Dedupe repeated data-URIs: store each unique image once, hydrate at runtime.
    import re as _re
    uris = {}
    def _key(m):
        uri = m.group(1)
        if uri not in uris:
            uris[uri] = f"i{len(uris)}"
        return f'data-u="{uris[uri]}" src=""'
    html = _re.sub(r'src="(data:image/[^"]+)"', _key, html)
    blob = json.dumps({v: k for k, v in uris.items()})
    hydrate = ('<script>const __U=' + blob +
               ';document.querySelectorAll("img[data-u]").forEach(i=>{i.src=__U[i.dataset.u]});</script>')
    html = html.replace('</body>', hydrate + '\n</body>')
    open(os.path.join(ROOT, 'preview.html'), 'w').write(html)


def build_seo_files(pages):
    urls = []
    for key in pages:
        if key == "thanks":
            continue
        loc = SITE_URL + "/" if key == "index" else f"{SITE_URL}/{key}"
        urls.append(f"  <url><loc>{loc}</loc></url>")
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "\n".join(urls) + "\n</urlset>\n")
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(sitemap)
    open(os.path.join(OUT, 'robots.txt'), 'w').write(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'assets'))
    for sub in ('work', 'featured', 'logos', 'news', 'team', 'video', 'y26'):
        shutil.copytree(os.path.join(ASSETS, sub), os.path.join(OUT, 'assets', sub))
    os.remove(os.path.join(OUT, 'assets', 'news', 'news.json'))
    shutil.copy(os.path.join(ASSETS, 'froliq-logo.svg'), os.path.join(OUT, 'assets'))
    shutil.copy(os.path.join(ASSETS, 'og.png'), os.path.join(OUT, 'assets'))
    # Hosted web apps (Unity WebGL builds) live in apps/<name>/ and are served at /<name>/.
    for app in sorted(os.listdir(os.path.join(ROOT, 'apps'))):
        if os.path.isdir(os.path.join(ROOT, 'apps', app)):
            shutil.copytree(os.path.join(ROOT, 'apps', app), os.path.join(OUT, app))
    open(os.path.join(OUT, 'CNAME'), 'w').write(CUSTOM_DOMAIN + '\n')

    pages = all_pages()
    for key, fn in pages.items():
        open(os.path.join(OUT, f'{key}.html'), 'w').write(fn(False))
    open(os.path.join(OUT, '404.html'), 'w').write(page_index(False).replace(
        '<h1>Step inside', '<h1>404 — page not found. Step inside', 1))
    # apps.html merged into work.html — keep old links alive with a redirect
    open(os.path.join(OUT, 'apps.html'), 'w').write(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0;url=/work#library">'
        f'<link rel="canonical" href="{SITE_URL}/work">'
        '<title>Froliq Work</title></head>'
        '<body><p>The app library moved — <a href="/work#library">see all work</a>.</p></body></html>')
    build_seo_files(pages)
    build_preview(pages)
    print(f"built {len(pages)} pages -> docs/ (+404, sitemap, robots), plus preview.html")


if __name__ == '__main__':
    main()
