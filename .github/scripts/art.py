import os
import pathlib
OUT=str(pathlib.Path(__file__).resolve().parents[2]/'assets')
THEMES={'dark':dict(fg='#E6EDF3',mu='#8B949E',ln='#30363D',sf='#161B22'),
        'light':dict(fg='#1F2328',mu='#59636E',ln='#D1D9E0',sf='#F6F8FA')}
AC='#E5532D'
SERIF="Georgia, 'Iowan Old Style', 'Noto Serif', 'Times New Roman', serif"
MONO="ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS="-apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

def header(t):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="430" viewBox="0 0 1200 430" role="img" aria-label="Nikhil Pratap Singh. I build AI systems that businesses can actually trust.">
  <g font-family="{MONO}" font-size="22" letter-spacing="2.5" fill="{t['mu']}">
    <text x="0" y="30">NIKHIL PRATAP SINGH</text>
    <text x="1200" y="30" text-anchor="end">ML ENGINEER · INDIA</text>
  </g>
  <rect x="0" y="52" width="1200" height="1" fill="{t['ln']}"/>
  <style>.u{{opacity:0;animation:u .9s cubic-bezier(.2,.8,.2,1) forwards}}@keyframes u{{from{{opacity:0;transform:translateY(24px)}}to{{opacity:1;transform:none}}}}
  .k{{stroke-dasharray:180;stroke-dashoffset:180;animation:k 1s 1.3s ease-out forwards}}@keyframes k{{to{{stroke-dashoffset:0}}}}
  .bl{{animation:bl 1.4s 2s ease-in-out infinite}}@keyframes bl{{50%{{opacity:.25}}}}</style>
  <g font-family="{SERIF}" font-size="84" fill="{t['fg']}" letter-spacing="-1.5">
    <text class="u" x="-4" y="160">I build AI systems</text>
    <text class="u" style="animation-delay:.15s" x="-4" y="258">that businesses can</text>
    <text class="u" style="animation-delay:.3s" x="-4" y="356">actually <tspan fill="{AC}" font-style="italic">trust.</tspan></text>
  </g>
  <path class="k" d="M294 374 C 340 367, 400 369, 458 363" fill="none" stroke="{AC}" stroke-width="3" stroke-linecap="round"/>
  <rect class="bl" x="0" y="401" width="14" height="14" fill="{AC}"/>
  <text x="28" y="415" font-family="{MONO}" font-size="22" letter-spacing="0.5" fill="{t['mu']}">Open to Software Engineer and AI Engineer roles</text>
</svg>'''

def box(x,y,w,h,label,t,accent=False,dashed=False):
    st=AC if accent else t['fg']
    d=' stroke-dasharray="6 6"' if dashed else ''
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{t["sf"]}" stroke="{st}" stroke-width="1.5"{d}/>'
            f'<text x="{x+w/2}" y="{y+h/2+8}" text-anchor="middle" font-family="{MONO}" font-size="22" fill="{st}">{label}</text>')

def arrow(x1,x2,y,t):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2-2}" y2="{y}" stroke="{t["mu"]}" stroke-width="1.5"/>'
            f'<path d="M{x2-10} {y-6} L{x2} {y} L{x2-10} {y+6}" fill="none" stroke="{t["mu"]}" stroke-width="1.5"/>')

def ops(t):
    names=['ingest','detect','decide','approve','execute','evaluate']
    w,h,gap=158,64,50; y=50; xs=[i*(w+gap) for i in range(6)]
    xs=[x+ (1200-(6*w+5*gap))/2 for x in xs]
    parts=[]
    for i,(x,n) in enumerate(zip(xs,names)):
        parts.append(box(x,y,w,h,n,t,accent=(n=='approve'),dashed=(n=='approve')))
        parts.append(f'<text x="{x}" y="{y-18}" font-family="{MONO}" font-size="16" fill="{t["mu"]}">0{i+1}</text>')
        if i<5: parts.append(arrow(x+w,xs[i+1],y+h/2,t))
    # learn loop
    x0=xs[0]+w/2; x5=xs[5]+w/2; yb=y+h
    parts.append(f'<path d="M{x5} {yb} V{yb+70} H{x0} V{yb+12}" fill="none" stroke="{t["mu"]}" stroke-width="1.5"/>')
    parts.append(f'<path d="M{x0-6} {yb+12} L{x0} {yb+2} L{x0+6} {yb+12}" fill="none" stroke="{t["mu"]}" stroke-width="1.5"/>')
    parts.append(f'<text x="{x0+40}" y="{yb+62}" font-family="{MONO}" font-size="20" fill="{t["mu"]}">learn</text>')
    parts.append(f'<text x="{xs[3]+w/2}" y="{y+h+32}" text-anchor="middle" font-family="{MONO}" font-size="17" fill="{AC}">human sign-off</text>')
    yc=y+h/2
    L=2*(xs[5]-xs[0])+2*(yb+70-yc); kp=(xs[3]-xs[0])/L; kp2=(xs[5]-xs[0])/L
    path=f"M{xs[0]+w/2} {yc} H{xs[5]+w/2} V{yb+70} H{x0} Z"
    parts.insert(0, f'<circle r="7" fill="{AC}"><animateMotion dur="7s" repeatCount="indefinite" keyPoints="0;{kp:.3f};{kp:.3f};{kp2:.3f};1" keyTimes="0;0.3;0.55;0.75;1" calcMode="linear" path="{path}"/></circle>')
    parts.append(f'<rect x="{xs[3]}" y="{y}" width="{w}" height="{h}" rx="4" fill="{AC}" opacity="0"><animate attributeName="opacity" values="0;0;.18;0;.18;0;0" keyTimes="0;.3;.36;.43;.49;.55;1" dur="7s" repeatCount="indefinite"/></rect>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="210" viewBox="0 0 1200 210" role="img" aria-label="Agent lifecycle: ingest, detect, decide, human approval, execute, evaluate, then learn and repeat.">
  {''.join(parts)}
</svg>'''

def ocr(t):
    m=t['mu']; f=t['fg']
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="A scanned Hindi and English invoice goes in, structured JSON comes out.">
  <g font-family="{MONO}" font-size="16" fill="{m}">
    <text x="0" y="24">INPUT · scan, photo or PDF</text>
    <text x="700" y="24">OUTPUT · structured JSON</text>
  </g>
  <rect x="0" y="44" width="500" height="236" rx="4" fill="{t['sf']}" stroke="{t['ln']}" stroke-width="1.5"/>
  <g font-family="{SANS}" fill="{f}">
    <text x="32" y="100" font-size="30">बिक्री चालान</text>
    <text x="32" y="148" font-size="24">Sharma Traders, Pune</text>
    <text x="32" y="194" font-size="24">Total  ₹ 12,480.00</text>
    <text x="32" y="240" font-size="24" font-style="italic" fill="{m}">paid in cash, 14/12</text>
  </g>
  <rect x="20" y="166" width="300" height="40" rx="3" fill="none" stroke="{AC}" stroke-width="1.5"/>
  <g><rect x="2" y="46" width="496" height="2" fill="{AC}" opacity=".7"/><animateTransform attributeName="transform" type="translate" values="0 0;0 230;0 230" keyTimes="0;.5;1" dur="5s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.55;1" dur="5s" repeatCount="indefinite"/></g>
  <line x1="530" y1="162" x2="668" y2="162" stroke="{m}" stroke-width="1.5"/>
  <path d="M658 156 L668 162 L658 168" fill="none" stroke="{m}" stroke-width="1.5"/>
  <style>.j{{opacity:0;animation:j 5s infinite}}.j1{{animation-delay:.0s}}@keyframes j{{0%,45%{{opacity:0}}55%,95%{{opacity:1}}100%{{opacity:0}}}}</style>
  <g font-family="{MONO}" font-size="22" fill="{f}">
    <text x="700" y="90">{{</text>
    <text class="j" style="animation-delay:0.00s" x="728" y="126"><tspan fill="{m}">"lang":</tspan> "hi+en",</text>
    <text class="j" style="animation-delay:0.25s" x="728" y="162"><tspan fill="{m}">"seller":</tspan> "Sharma Traders",</text>
    <text class="j" style="animation-delay:0.50s" x="728" y="198"><tspan fill="{m}">"total":</tspan> <tspan fill="{AC}">12480.00</tspan>,</text>
    <text class="j" style="animation-delay:0.75s" x="728" y="234"><tspan fill="{m}">"handwritten":</tspan> true</text>
    <text x="700" y="270">}}</text>
  </g>
</svg>'''

def btn(label,t,primary):
    fill=t['fg'] if primary else 'none'; tc=t['sf'] if primary else t['fg']
    icon=(f'<path d="M30 27 l7 7 l13 -14" fill="none" stroke="{tc}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' if primary
          else f'<path d="M31 18 l16 16 M47 18 l-16 16" stroke="{tc}" stroke-width="2.6" stroke-linecap="round"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="200" height="52" viewBox="0 0 200 52" role="img" aria-label="{label}">
  <rect x="1" y="1" width="198" height="50" rx="6" fill="{fill}" stroke="{t['fg']}" stroke-width="1.5"/>{icon}
  <text x="66" y="33" font-family="{SANS}" font-size="19" font-weight="600" fill="{tc}">{label}</text>
</svg>'''

def site(t):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="150" viewBox="0 0 1200 150" role="img" aria-label="Open the interactive portfolio">
  <style>.ar{{animation:ar 1.6s ease-in-out infinite}}@keyframes ar{{50%{{transform:translateX(10px)}}}}
  .sp{{transform-origin:110px 75px;animation:sp 9s linear infinite}}@keyframes sp{{to{{transform:rotate(360deg)}}}}</style>
  <rect x="1" y="1" width="1198" height="148" rx="10" fill="{t['sf']}" stroke="{t['ln']}" stroke-width="1.5"/>
  <g class="sp"><circle cx="110" cy="75" r="40" fill="none" stroke="{t['ln']}" stroke-width="1.5"/>
  <circle cx="110" cy="35" r="7" fill="{AC}"/></g>
  <text x="190" y="68" font-family="{SERIF}" font-size="40" fill="{t['fg']}">Open the interactive portfolio</text>
  <text x="190" y="104" font-family="{SANS}" font-size="21" fill="{t['mu']}">Approve an agent's decisions, scan a Hindi invoice live, explore the work.</text>
  <g class="ar"><path d="M1090 75 h50 M1122 57 l18 18 -18 18" fill="none" stroke="{t['fg']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></g>
</svg>'''

for name,t in THEMES.items():
    open(f'{OUT}/site-{name}.svg','w').write(site(t))
for name,t in THEMES.items():
    open(f'{OUT}/btn-approve-{name}.svg','w').write(btn('Approve',t,True))
    open(f'{OUT}/btn-reject-{name}.svg','w').write(btn('Reject',t,False))
for name,t in THEMES.items():
    for fn,g in [('header',header),('ops',ops),('ocr',ocr)]:
        open(f'{OUT}/{fn}-{name}.svg','w').write(g(t))
print('ok')
