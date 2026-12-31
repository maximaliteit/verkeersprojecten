# Maakt het logo: een radar met een kaart erachter. Draai vanuit de hoofdmap: python3 kaartdata/logo.py
# Schrijft site/logo.svg, site/logo-rand.svg (klein, op donker) en site/favicon.svg (klein), en op een Mac de png's in geo/ voor plaatjes.py.
import math,os,shutil,subprocess,tempfile
NAVY,OR,BLAUW='#173a5e','#f07d14','#6db8ec'
P=lambda a,r:(256+r*math.cos(math.radians(a)),256-r*math.sin(math.radians(a)))
def wig(a,b,r,o):
    x,y=P(a,r);u,v=P(b,r);return f'<path d="M256 256L{x:.1f} {y:.1f}A{r} {r} 0 0 0 {u:.1f} {v:.1f}Z" fill="{BLAUW}" opacity="{o}"/>'
# Verzonnen kaart: ring om een stad, snelwegen, kleinere wegen, een spoorlijn en een rivier
SNEL=['M-10 330C90 318 130 330 176 372S300 440 372 408S450 300 530 286','M150 -10C160 90 120 150 128 226S190 330 176 372S130 470 140 530','M372 408C360 330 392 250 372 180S330 60 344 -10','M128 226C200 190 300 160 372 180']
WEG=['M-10 170C50 180 90 210 128 226','M60 -10C80 80 40 180 60 260S40 420 60 530','M250 -10C240 60 262 110 254 176S230 330 268 424S270 480 262 530','M128 290C200 300 300 270 384 290S470 210 530 200','M372 180C430 150 470 120 530 110','M372 408C410 450 440 480 450 530','M176 90C230 110 300 100 338 70']
SPOOR='M-10 450C120 430 190 330 256 256S420 90 530 30'
RIV='M-10 60C70 40 110 100 190 130S230 240 320 240S470 340 530 380'
def icoon(i,klein=False,rand=False,vol=False):
    # klein: minder details, voor een tabblad. rand: witte rand, voor een donkere achtergrond. vol: vierkant, voor telefoons.
    A,R=42,372 if vol else 240;b=38 if klein else 24;st=76 if klein else 48;sk=b*.55
    vlak=f'<rect width="512" height="512" fill="{NAVY}"/>' if vol else f'<circle cx="256" cy="256" r="{R}" fill="{NAVY}"/>'
    s=f'<defs><clipPath id="d{i}"><circle cx="256" cy="256" r="{R}"/></clipPath><clipPath id="a{i}"><rect x="256" y="{256-b/2}" width="{R+4}" height="{b}"/></clipPath></defs>{vlak}<g clip-path="url(#d{i})" fill="none" stroke-linecap="round">'
    L=lambda P,k,w,o:''.join(f'<path d="{p}" stroke="{k}" stroke-width="{w}" stroke-opacity="{o}"/>' for p in P)
    if klein:s+=L(SNEL[:3],'#8fc3ea',20,.5)
    else:s+=L([RIV],'#2f78a8',22,.55)+L(WEG,'#8fc3ea',5,.42)+L(SNEL,'#a9d2f0',11,.62)
    s+=wig(A,A+100,R,.36) if klein else ''.join(wig(A,A+w,R,.15) for w in (28,56,84,112))
    if not klein:s+=''.join(f'<circle cx="256" cy="256" r="{r}" stroke="#fff" stroke-opacity=".22" stroke-width="4"/>' for r in (84,162))
    s+=f'<g transform="rotate({-A} 256 256)"><g clip-path="url(#a{i})" stroke="none"><rect x="256" y="{256-b/2}" width="{R+4}" height="{b}" fill="#fff"/>';x=256-st/2
    while x<256+R+st:s+=f'<path d="M{x} {256+b/2}h{st/2}l{sk:.1f} {-b}h{-st/2}z" fill="{OR}"/>';x+=st
    s+=f'</g></g></g><circle cx="256" cy="256" r="{32 if klein else 20}" fill="#fff"/>'
    x,y=P(126,146) if klein else P(116,150);x,y=round(x),round(y)
    if not klein:s+=f'<circle cx="{x}" cy="{y}" r="62" fill="{OR}" opacity=".38"/>'
    s+=f'<circle cx="{x}" cy="{y}" r="{62 if klein else 34}" fill="{OR}" stroke="#fff" stroke-width="{16 if klein else 10}"/>'
    if rand:s+=f'<circle cx="256" cy="256" r="{R+6}" fill="none" stroke="#fff" stroke-width="12"/>'
    return s
def svg(pad,lijf):
    with open(pad,'w') as f:f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">{lijf}</svg>')
if __name__=='__main__':
    svg('site/logo.svg',icoon('a'));svg('site/logo-rand.svg',icoon('a',klein=True,rand=True));svg('site/favicon.svg',icoon('a',klein=True))
    if shutil.which('sips'):
        with tempfile.TemporaryDirectory() as m:
            for n,l in(('logo-rand',icoon('a',rand=True)),('logo-vol',icoon('a',vol=True))):
                p=os.path.join(m,n+'.svg');svg(p,l);subprocess.run(['sips','-s','format','png',p,'--out',f'geo/{n}.png'],check=True,capture_output=True)
