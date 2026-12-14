"""The look of the app: a dark 'Buenos Aires at night' theme in celeste and sun-gold."""

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700;9..144,800&family=Manrope:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
:root{--bg:#070B16;--ink:#E8ECF7;--mut:#8A95B2;--dim:#5B6788;--line:rgba(255,255,255,.09);
 --cel:#7CC4FF;--gold:#FFC145;--coral:#F97362;--mint:#5EEAD4;--vio:#A78BFA;--rose:#F472B6;
 --serif:'Fraunces',Georgia,'Times New Roman',serif;--sans:'Manrope',system-ui,-apple-system,'Segoe UI',sans-serif;
 --mono:'IBM Plex Mono',ui-monospace,Consolas,monospace}
html,body,.stApp,[class*="css"]{font-family:var(--sans)}
.stApp{background:var(--bg);color:var(--ink)}
header[data-testid="stHeader"]{background:transparent}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{visibility:hidden;height:0}
.block-container{padding:1.4rem 2rem 3rem;max-width:1500px;position:relative;z-index:1}

/* ambient night sky: drifting glows + faint street grid */
.stApp::before{content:"";position:fixed;inset:-15%;z-index:0;pointer-events:none;filter:blur(30px);
 background:radial-gradient(36% 32% at 12% 14%,rgba(124,196,255,.20),transparent 70%),
 radial-gradient(32% 30% at 88% 10%,rgba(255,193,69,.16),transparent 70%),
 radial-gradient(40% 36% at 70% 96%,rgba(249,115,98,.13),transparent 70%),
 radial-gradient(30% 30% at 25% 90%,rgba(167,139,250,.14),transparent 70%);
 animation:drift 26s ease-in-out infinite alternate}
.stApp::after{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
 background-image:linear-gradient(rgba(255,255,255,.03) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.03) 1px,transparent 1px);
 background-size:46px 46px;-webkit-mask-image:radial-gradient(ellipse at 50% 30%,#000 0%,transparent 75%);mask-image:radial-gradient(ellipse at 50% 30%,#000 0%,transparent 75%)}

/* ------------------------------ sidebar ------------------------------ */
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0C1328 0%,#080D1C 100%);border-right:1px solid var(--line);z-index:3}
section[data-testid="stSidebar"] .block-container,section[data-testid="stSidebar"]>div{padding-top:1rem}
.brand{display:flex;align-items:center;gap:12px;padding:4px 2px 18px}
.brand-mark{width:44px;height:44px;border-radius:14px;display:flex;align-items:center;justify-content:center;
 background:radial-gradient(circle at 30% 25%,rgba(255,193,69,.35),rgba(124,196,255,.10));border:1px solid rgba(255,193,69,.35);
 box-shadow:0 0 24px -4px rgba(255,193,69,.5)}
.brand-mark svg{animation:spin 40s linear infinite}
.brand-t{font-family:var(--serif);font-weight:800;font-size:1.4rem;letter-spacing:-.02em;line-height:1}.brand-t span{color:var(--gold)}
.brand-s{font-family:var(--mono);font-size:.56rem;letter-spacing:.2em;color:var(--mut);margin-top:5px}
.side-h{font-family:var(--mono);font-size:.6rem;letter-spacing:.2em;color:var(--dim);margin:20px 0 6px;display:flex;align-items:center;gap:8px}
.side-h::after{content:"";flex:1;height:1px;background:var(--line)}
section[data-testid="stSidebar"] div[role="radiogroup"]{gap:3px}
section[data-testid="stSidebar"] div[role="radiogroup"] label{width:100%;padding:10px 14px;border-radius:12px;border:1px solid transparent;
 transition:all .2s;cursor:pointer;margin:0}
section[data-testid="stSidebar"] div[role="radiogroup"] label>div:first-child{display:none}
section[data-testid="stSidebar"] div[role="radiogroup"] label p{font-weight:600;font-size:.92rem;color:var(--mut)}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:rgba(255,255,255,.05)}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover p{color:var(--ink)}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,rgba(124,196,255,.18),rgba(124,196,255,.04));
 border-color:rgba(124,196,255,.3);box-shadow:inset 3px 0 0 var(--cel)}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p{color:#fff}

/* widgets */
div[data-testid="stSelectbox"] label p,div[data-testid="stNumberInput"] label p,div[data-testid="stSlider"] label p,div[data-testid="stTextInput"] label p{
 font-family:var(--mono);font-size:.62rem;letter-spacing:.12em;text-transform:uppercase;color:var(--mut)}
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div,div[data-baseweb="base-input"]{background:rgba(255,255,255,.05)!important;
 border:1px solid var(--line)!important;border-radius:12px!important;min-height:40px;font-size:.84rem}
div[data-baseweb="select"]>div:hover,div[data-baseweb="input"]>div:focus-within{border-color:rgba(124,196,255,.5)!important}
.stButton button,.stFormSubmitButton button{background:rgba(255,255,255,.05);border:1px solid var(--line);color:var(--ink);border-radius:12px;
 font-weight:600;font-size:.8rem;transition:all .2s}
.stButton button:hover,.stFormSubmitButton button:hover{border-color:var(--cel);color:var(--cel);background:rgba(124,196,255,.08)}
details[data-testid="stExpander"]{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.03)}
.st-key-console{background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,.025));border:1px solid var(--line)!important;border-radius:20px!important;
 padding:10px 14px 4px;box-shadow:0 20px 50px -24px rgba(0,0,0,.7),inset 0 1px 0 rgba(255,255,255,.07)}
.st-key-askside .stButton button{display:flex;justify-content:space-between;width:100%;text-align:left;font-size:.74rem;font-weight:500;padding:.4rem .7rem;
 min-height:0;background:transparent;border:0;border-bottom:1px solid var(--line);border-radius:0;color:var(--mut)}
.st-key-askside .stButton button::after{content:"→";color:var(--dim);margin-left:auto}
.st-key-askside .stButton button:hover{color:var(--gold);background:rgba(255,193,69,.06)}

/* ------------------------------ layout + cards ------------------------------ */
.bz{display:flex;flex-direction:column;gap:16px}
.grid{display:grid;min-width:0}.stack{display:flex;flex-direction:column;gap:14px;min-width:0}
.card{position:relative;background:linear-gradient(180deg,rgba(255,255,255,.065),rgba(255,255,255,.025));border:1px solid var(--line);border-radius:20px;
 padding:20px 22px;overflow:hidden;min-width:0;box-shadow:0 20px 50px -24px rgba(0,0,0,.75),inset 0 1px 0 rgba(255,255,255,.07);
 animation:rise .8s cubic-bezier(.2,.7,.2,1) backwards;transition:transform .35s cubic-bezier(.2,.7,.2,1),border-color .35s,box-shadow .35s}
.card>*{position:relative}
.card:hover{transform:translateY(-3px);border-color:rgba(124,196,255,.32);box-shadow:0 28px 60px -22px rgba(0,0,0,.85),0 0 0 1px rgba(124,196,255,.08),inset 0 1px 0 rgba(255,255,255,.1)}
.bz>*:nth-child(2),.grid>.card:nth-child(2){animation-delay:.1s}.bz>*:nth-child(3){animation-delay:.2s}.bz>*:nth-child(4){animation-delay:.3s}.bz>*:nth-child(5){animation-delay:.4s}
.c-h{display:flex;justify-content:space-between;align-items:flex-start;gap:14px;margin-bottom:12px}
.c-k{font-family:var(--mono);font-size:.58rem;letter-spacing:.2em;color:var(--gold);text-transform:uppercase;display:flex;align-items:center;gap:8px;margin-bottom:6px}
.c-k::before{content:"";width:14px;height:1px;background:var(--gold)}
.c-t{font-family:var(--serif);font-size:1.25rem;font-weight:700;letter-spacing:-.01em;line-height:1.15}
.c-s{font-size:.74rem;color:var(--mut);margin-top:5px;line-height:1.45;max-width:60ch}
.c-r{text-align:right;white-space:nowrap}.c-r b{font-family:var(--serif);font-size:1.6rem;font-weight:700;display:block;line-height:1}.c-r span{font-family:var(--mono);font-size:.58rem;letter-spacing:.1em;color:var(--mut);text-transform:uppercase}

/* ------------------------------ hero + ticker ------------------------------ */
.hero{position:relative;overflow:hidden;padding:34px 38px 32px;border-radius:26px;border:1px solid var(--line);animation:rise .8s cubic-bezier(.2,.7,.2,1) backwards;
 background:radial-gradient(520px 260px at 92% 0%,rgba(255,193,69,.18),transparent 70%),radial-gradient(500px 300px at 0% 100%,rgba(124,196,255,.14),transparent 70%),
 linear-gradient(135deg,rgba(255,255,255,.06),rgba(255,255,255,.015))}
.hero>*{position:relative;z-index:1}
.hero-art{position:absolute!important;right:-70px;top:-110px;width:420px;height:420px;opacity:.55;z-index:0!important;animation:spin 150s linear infinite;pointer-events:none}
.eyebrow{font-family:var(--mono);font-size:.64rem;letter-spacing:.22em;color:var(--cel);display:flex;align-items:center;gap:10px;text-transform:uppercase}
.eyebrow i{width:7px;height:7px;border-radius:50%;background:var(--mint);box-shadow:0 0 0 0 rgba(94,234,212,.6);animation:ping 2.2s ease-out infinite}
.hero h1{font-family:var(--serif);font-weight:700;font-size:2.55rem;line-height:1.08;letter-spacing:-.025em;margin:14px 0 12px;max-width:21em;padding:0}
.hero h1 em{font-style:normal;background:linear-gradient(90deg,var(--gold),#FFE29A 50%,var(--gold));background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shimmer 6s linear infinite}
.hero p{font-size:.92rem;color:var(--mut);max-width:60ch;margin:0}
.bz>*{min-width:0}
.ticker{overflow:hidden;contain:inline-size;width:100%;border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:11px 0;
 -webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent)}
.tk-track{display:flex;gap:42px;width:max-content;animation:marquee 80s linear infinite}.ticker:hover .tk-track{animation-play-state:paused}
.tk{font-family:var(--mono);font-size:.72rem;color:var(--mut);white-space:nowrap}.tk b{color:var(--ink);font-weight:600;margin-right:8px}
.tk em{font-style:normal;margin-left:7px;font-weight:600}.tk .up{color:var(--gold)}.tk .dn{color:var(--cel)}

/* stats + highlights */
.stat{padding:16px 18px;border-radius:16px}.stat .c-k{margin-bottom:4px}
.stat-v{font-family:var(--serif);font-size:2.2rem;font-weight:700;letter-spacing:-.03em;line-height:1.05;margin:6px 0 2px}
.stat-d{font-size:.7rem;color:var(--mut)}.stat-s{margin-top:6px}
.d-up{color:var(--gold);font-weight:700}.d-dn{color:var(--cel);font-weight:700}.d-fl{color:var(--mut);font-weight:700}
.hl{display:flex;flex-direction:column;gap:2px}
.hl-r{display:grid;grid-template-columns:34px 1fr auto;gap:12px;align-items:center;padding:11px 4px;border-bottom:1px solid var(--line);transition:background .2s,transform .2s}
.hl-r:last-child{border:0}.hl-r:hover{background:rgba(255,255,255,.035);transform:translateX(3px)}
.hl-i{width:34px;height:34px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-size:.95rem;background:var(--c);color:#06101f;font-weight:800}
.hl-n{font-weight:700;font-size:.88rem}.hl-k{font-family:var(--mono);font-size:.56rem;letter-spacing:.14em;color:var(--mut);text-transform:uppercase}
.hl-v{font-family:var(--mono);font-size:.82rem;font-weight:600;text-align:right}.hl-v small{display:block;font-size:.6rem;color:var(--mut);font-weight:400}

/* sparklines */
.sp-l{animation:draw 1.6s .3s cubic-bezier(.4,.1,.2,1) forwards}.sp-a{animation:fadein 1.4s .5s backwards}
.sp-d{transform-box:fill-box;transform-origin:center;animation:breathe 2.4s ease-in-out infinite}
.sl-l,.sl-d,.sl-t{opacity:0;transition:opacity .12s;pointer-events:none}.sl-l{stroke:var(--mut);stroke-width:1;stroke-dasharray:3 3}
.sl-t{font-family:var(--mono);font-size:10px;font-weight:600;fill:#fff;paint-order:stroke;stroke:#0A1020;stroke-width:3px}
.sl:hover .sl-l,.sl:hover .sl-d,.sl:hover .sl-t{opacity:1}

/* map */
.mapw svg{display:block;width:100%;height:auto;overflow:hidden;border-radius:16px}
.scan{animation:scan 9s linear infinite}
.ripple{transform-box:fill-box;transform-origin:center;animation:ripple 3.2s ease-out infinite}
.mk{cursor:pointer}.mk-core{transform-box:fill-box;transform-origin:center;transition:transform .25s cubic-bezier(.2,.7,.2,1)}.mk:hover .mk-core{transform:scale(1.6)}
.mk-lb{opacity:0;transition:opacity .2s;pointer-events:none}.mk-lb.on,.mk:hover .mk-lb{opacity:1}
.mk-t{font-family:var(--sans);font-size:11px;font-weight:700;fill:#fff;paint-order:stroke;stroke:#070B16;stroke-width:3.5px}
.mk-s{font-family:var(--mono);font-size:9px;fill:#9fb0d4;paint-order:stroke;stroke:#070B16;stroke-width:3px}
.gl{display:flex;align-items:center;gap:12px;font-family:var(--mono);font-size:.64rem;color:var(--mut);margin-top:12px}
.gl i{flex:1;height:8px;border-radius:6px;background:linear-gradient(90deg,#3B5BDB,#7CC4FF 38%,#FFC145 70%,#F97362)}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.68rem;color:var(--mut);margin-top:12px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:6px;vertical-align:-1px}

/* skyline */
.bld{transform-box:fill-box;transform-origin:50% 100%;animation:grow 1.1s cubic-bezier(.2,.8,.2,1) backwards;cursor:pointer;transition:filter .25s}
.bld:hover{filter:brightness(1.35) drop-shadow(0 0 14px rgba(255,193,69,.55))}
.tw{animation:twinkle 5s ease-in-out infinite alternate}.tw2{animation:twinkle 7s ease-in-out infinite alternate-reverse}
.blink{animation:blink 1.8s ease-in-out infinite}
.sky-n{font-family:var(--sans);font-size:11px;font-weight:600;fill:#c7d2ee}.sky-v{font-family:var(--mono);font-size:10.5px;font-weight:600;fill:#fff}
.moon{animation:breathe 7s ease-in-out infinite;transform-box:fill-box;transform-origin:center}

/* ridgeline */
.ridge{transition:opacity .2s;cursor:pointer}.rl:hover .ridge{opacity:.3}.rl .ridge:hover{opacity:1}
.rl-l{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);animation:draw 1.8s cubic-bezier(.4,.1,.2,1) forwards}
.rl-n{font-family:var(--sans);font-size:11.5px;font-weight:700;fill:#dbe4fb}.rl-v{font-family:var(--mono);font-size:9.5px;fill:var(--mut)}
.ax{font-family:var(--mono);font-size:9.5px;fill:#6b7898}.ax-b{font-family:var(--mono);font-size:9px;font-weight:600;letter-spacing:.1em;fill:#6b7898}

/* heat grid */
.hc{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.2,.8,.2,1) backwards;transition:filter .15s}.hc:hover{filter:brightness(1.5);stroke:#fff;stroke-width:1}

/* head to head + ranked rows */
.bfs{display:flex;flex-direction:column;gap:14px;margin-top:6px}
.bf-l{text-align:center;font-family:var(--mono);font-size:.6rem;letter-spacing:.16em;color:var(--mut);text-transform:uppercase;margin-bottom:5px}
.bf{display:grid;grid-template-columns:1fr 1fr;gap:4px;align-items:center}
.bf-a,.bf-b{height:30px;position:relative;background:rgba(255,255,255,.04);border-radius:8px;overflow:hidden;display:flex;align-items:center}
.bf-a{justify-content:flex-end;border-radius:8px 3px 3px 8px}.bf-b{border-radius:3px 8px 8px 3px}
.bf-a i,.bf-b i{position:absolute;top:0;bottom:0;animation:growx 1.2s .2s cubic-bezier(.2,.7,.2,1) backwards}
.bf-a i{right:0;transform-origin:right;background:linear-gradient(270deg,rgba(124,196,255,.85),rgba(124,196,255,.25))}
.bf-b i{left:0;transform-origin:left;background:linear-gradient(90deg,rgba(255,193,69,.85),rgba(255,193,69,.25))}
.bf-a span,.bf-b span{position:relative;font-family:var(--mono);font-size:.78rem;font-weight:600;padding:0 10px;z-index:1}
.bf-w{box-shadow:0 0 0 1px rgba(255,255,255,.25)}
.vs{font-family:var(--serif);font-size:1.5rem;font-weight:800;color:var(--dim);text-align:center}
.who{display:flex;justify-content:space-between;gap:12px;margin-bottom:10px}
.who div{font-family:var(--serif);font-size:1.45rem;font-weight:700;display:flex;align-items:center;gap:10px}.who i{width:12px;height:12px;border-radius:4px}
.verdict{margin-top:16px;padding:14px 16px;border-radius:14px;background:rgba(255,193,69,.07);border:1px solid rgba(255,193,69,.22);font-size:.86rem;line-height:1.55}
.verdict b{color:var(--gold)}
.rk{display:grid;grid-template-columns:30px 1.5fr 2.4fr .8fr .8fr;gap:12px;align-items:center;padding:9px 6px;border-bottom:1px solid var(--line);font-size:.82rem;transition:background .2s}
.rk:hover{background:rgba(255,255,255,.04)}.rk-h{font-family:var(--mono);font-size:.58rem;letter-spacing:.14em;color:var(--dim);text-transform:uppercase;border-color:var(--line)}
.rk-i{font-family:var(--mono);color:var(--dim);font-weight:600}.rk-n{font-weight:700;display:flex;align-items:center;gap:9px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rk-n small{color:var(--mut);font-weight:500;font-size:.66rem}
.rk-b{display:flex;align-items:center;gap:10px}.rk-b em{flex:1;height:8px;background:rgba(255,255,255,.06);border-radius:5px;overflow:hidden;display:block}
.rk-b em i{display:block;height:100%;border-radius:5px;transform-origin:left;animation:growx 1.1s .25s cubic-bezier(.2,.7,.2,1) backwards}
.rk-b b{font-family:var(--mono);font-size:.78rem;min-width:64px;text-align:right}.rk-m{font-family:var(--mono);font-size:.76rem;color:var(--mut);text-align:right}

.two{display:grid;grid-template-columns:1.3fr 1fr;gap:34px;align-items:center}
@media (max-width:1100px){.two{grid-template-columns:1fr}}
/* donut + columns + tier mix */
.donut{display:grid;grid-template-columns:190px 1fr;gap:20px;align-items:center}
.donut circle.seg{animation:ringdraw 1.4s cubic-bezier(.3,.6,.2,1) backwards;transition:stroke-width .2s}.donut circle.seg:hover{stroke-width:26}
.dl{display:flex;flex-direction:column;gap:9px}.dl div{display:flex;align-items:center;gap:9px;font-size:.78rem}.dl i{width:10px;height:10px;border-radius:3px;flex:none}
.dl span{margin-left:auto;font-family:var(--mono);font-size:.72rem;color:var(--mut)}
.cols{display:flex;align-items:flex-end;gap:14px;height:210px;padding-top:16px}
.col{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;gap:7px}
.col-b{width:100%;border-radius:10px 10px 4px 4px;transform-origin:bottom;animation:growy 1.2s cubic-bezier(.2,.8,.2,1) backwards;transition:filter .2s}.col:hover .col-b{filter:brightness(1.3)}
.col-v{font-family:var(--mono);font-size:.72rem;font-weight:600}.col-l{font-family:var(--mono);font-size:.58rem;color:var(--mut);text-align:center;line-height:1.35}
.tm{margin-bottom:14px}.tm-n{font-size:.8rem;font-weight:700;display:flex;justify-content:space-between;margin-bottom:6px}.tm-n span{color:var(--mut);font-weight:500;font-family:var(--mono);font-size:.7rem}
.tm-b{display:flex;height:28px;border-radius:10px;overflow:hidden;gap:2px}.tm-s{display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:.64rem;font-weight:700;color:#06101f;animation:fadein 1s .3s backwards}

/* lab */
.cbs{display:flex;flex-direction:column;gap:16px;margin-top:8px}
.cb{display:grid;grid-template-columns:96px 1fr 104px;gap:12px;align-items:center}
.cb-n{font-size:.82rem;font-weight:700}.cb-n em{font-style:normal;font-family:var(--mono);font-size:.52rem;letter-spacing:.1em;background:rgba(94,234,212,.15);color:var(--mint);padding:2px 7px;border-radius:8px;margin-left:5px;vertical-align:1px}
.cb-t{height:20px;background:rgba(255,255,255,.05);border-radius:10px;overflow:hidden}.cb-t i{display:block;height:100%;border-radius:10px;transform-origin:left;animation:growx 1.2s .25s cubic-bezier(.2,.7,.2,1) backwards}
.cb-v{font-family:var(--mono);font-size:.82rem;font-weight:600}.cb-v span{display:block;font-size:.62rem;color:var(--mut);font-weight:400}
.db{display:grid;grid-template-columns:132px 1fr 70px;gap:12px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line)}.db:last-child{border:0}
.db-n{font-family:var(--mono);font-size:.66rem;color:var(--mut)}.db-t{position:relative;height:22px}
.db-t u{position:absolute;left:0;right:0;top:50%;height:1px;background:rgba(255,255,255,.08)}
.db-l{position:absolute;top:50%;height:3px;margin-top:-1.5px;background:linear-gradient(90deg,var(--cel),var(--gold));border-radius:2px;opacity:.7;animation:growx 1s .3s backwards;transform-origin:left}
.db-p,.db-a{position:absolute;top:50%;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%;animation:pop .8s .4s backwards}
.db-p{background:var(--cel);box-shadow:0 0 12px var(--cel)}.db-a{background:var(--gold);box-shadow:0 0 12px var(--gold)}
.db-v{font-family:var(--mono);font-size:.72rem;text-align:right}
.drs{display:flex;flex-direction:column;gap:9px;margin-top:6px}
.dr{display:grid;grid-template-columns:132px 1fr 80px;gap:10px;align-items:center}
.dr-n{font-size:.76rem;font-weight:600;text-align:right;color:#c7d2ee;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.dr-t{position:relative;height:14px}.dr-t u{position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:rgba(255,255,255,.18)}
.dr-t i{position:absolute;top:1px;bottom:1px;border-radius:7px;animation:growx 1.1s .25s cubic-bezier(.2,.7,.2,1) backwards}
.dr-t i.pos{transform-origin:left;background:linear-gradient(90deg,rgba(94,234,212,.4),var(--mint))}.dr-t i.neg{transform-origin:right;background:linear-gradient(270deg,rgba(249,115,98,.4),var(--coral))}
.dr-v{font-family:var(--mono);font-size:.74rem;font-weight:600}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:6px}
.tile{border-top:2px solid var(--c);padding:10px 2px 0}.tile-t{font-family:var(--mono);font-size:.56rem;letter-spacing:.16em;color:var(--mut);text-transform:uppercase}
.tile-v{font-family:var(--serif);font-size:1.5rem;font-weight:700;margin-top:3px}.tile-s{font-size:.68rem;color:var(--mut);margin-top:2px}

/* appraiser */
.est{padding:4px 0}.est-v{font-family:var(--serif);font-size:4.4rem;font-weight:800;letter-spacing:-.04em;line-height:1;
 background:linear-gradient(90deg,var(--cel),var(--gold),var(--coral),var(--gold),var(--cel));background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shimmer 7s linear infinite}
.est-s{font-size:.84rem;color:var(--mut);margin:10px 0 28px}
.est-track{position:relative;height:22px;background:rgba(255,255,255,.06);border-radius:12px}
.est-band{position:absolute;top:0;bottom:0;background:rgba(255,255,255,.16);border-radius:12px}
.est-err{position:absolute;top:5px;bottom:5px;background:linear-gradient(90deg,var(--cel),var(--gold));border-radius:8px;transform-origin:left;animation:growx 1.3s .3s backwards}
.est-mark{position:absolute;top:-7px;bottom:-7px;width:5px;margin-left:-2px;background:#fff;border-radius:4px;box-shadow:0 0 16px rgba(255,255,255,.7);animation:ping 2s ease-out infinite}
.est-med{position:absolute;top:-5px;bottom:-5px;width:2px;margin-left:-1px;background:var(--gold);border-radius:2px}
.est-scale{position:relative;height:18px;margin-top:9px}.est-scale span{position:absolute;transform:translateX(-50%);font-family:var(--mono);font-size:.6rem;color:var(--dim)}
.est-key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:.7rem;color:var(--mut);margin-top:14px}.est-key i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.gauge-w{display:flex;justify-content:center}.gauge-w svg{width:100%;max-width:300px;height:auto;display:block}
.g-arc{animation:gdraw 1.8s cubic-bezier(.3,.6,.2,1) backwards}
.wf-b{animation:pop .8s cubic-bezier(.2,.8,.2,1) backwards;transform-box:fill-box;transform-origin:50% 100%}
.wf-v{font-family:var(--mono);font-size:11px;font-weight:700}.wf-n{font-size:11.5px;font-weight:600;fill:#c7d2ee}

/* analyst note + chat */
.note{position:relative;overflow:hidden;padding:18px 22px 18px 26px;border-radius:18px;background:linear-gradient(90deg,rgba(255,193,69,.10),rgba(255,193,69,.02));
 border:1px solid rgba(255,193,69,.28);animation:rise .6s cubic-bezier(.2,.7,.2,1) backwards}
.note::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--gold)}
.note-q{font-family:var(--mono);font-size:.62rem;letter-spacing:.16em;color:var(--gold);text-transform:uppercase;margin-bottom:6px}
.note-a{font-size:.9rem;line-height:1.6;color:var(--ink)}.note-a ul{margin:8px 0 0 18px;padding:0}.note-a li{margin-bottom:3px}
.ap{padding:2px 0}.ap-orb{width:30px;height:30px;border-radius:50%;flex:none;background:radial-gradient(circle at 30% 28%,#fff,var(--gold) 55%,#b06b00);box-shadow:0 0 18px rgba(255,193,69,.5);animation:breathe 4s ease-in-out infinite}
.msg{font-size:.76rem;line-height:1.5;color:#c7d2ee;margin-bottom:10px;animation:fadein .5s backwards}
.msg.q{background:rgba(255,255,255,.07);border-radius:12px;padding:6px 11px;margin-left:auto;width:fit-content;max-width:92%}
.msg.a ul{margin:6px 0 0 16px;padding:0}.msg b{color:var(--gold)}
.fine{font-family:var(--mono);font-size:.56rem;letter-spacing:.06em;color:var(--dim);text-align:center;margin-top:10px}

/* motion */
@keyframes rise{from{opacity:0;transform:translateY(18px) scale(.985)}}
@keyframes drift{0%{transform:translate3d(-4%,-3%,0) scale(1)}100%{transform:translate3d(5%,4%,0) scale(1.15)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes marquee{to{transform:translateX(-50%)}}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes fadein{from{opacity:0}}
@keyframes growx{from{transform:scaleX(0)}}
@keyframes growy{from{transform:scaleY(0)}}
@keyframes grow{from{transform:scaleY(0);opacity:0}}
@keyframes pop{from{opacity:0;transform:scale(.4)}}
@keyframes shimmer{to{background-position:-200% 0}}
@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.1)}}
@keyframes ping{0%{box-shadow:0 0 0 0 rgba(94,234,212,.55)}100%{box-shadow:0 0 0 12px rgba(94,234,212,0)}}
@keyframes scan{from{transform:translateX(-120px)}to{transform:translateX(900px)}}
@keyframes ripple{0%{transform:scale(1);opacity:.7}100%{transform:scale(4.2);opacity:0}}
@keyframes twinkle{0%,100%{opacity:0}45%,55%{opacity:.85}}
@keyframes blink{0%,100%{opacity:.15}50%{opacity:1}}
@keyframes ringdraw{from{stroke-dasharray:0 var(--c)}}
@keyframes gdraw{from{stroke-dashoffset:var(--L)}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.sp-l,.rl-l{stroke-dashoffset:0!important}}
@media (max-width:1100px){.grid{grid-template-columns:1fr!important}.hero h1{font-size:1.9rem}.rk{grid-template-columns:26px 1.4fr 2fr}.rk>:nth-child(n+4){display:none}}
"""
