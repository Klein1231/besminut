# Shared helpers for the microprocessors-lab course (ATmega8 + Proteus labs).
import json,os,re,sys,subprocess,tempfile,html
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import T,TL,B,A,P,S,F,CHECK,AN,PF,LEAD
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CID='microprocessors-lab'
OUT=f'{ROOT}/courses/{CID}'
os.makedirs(OUT,exist_ok=True)
course={"id":CID,"name":"Микропроцессор зертханасы (ATmega8, Proteus)","lang":"kk","space":"courses"}
def H(t):return f'<h2>{t}</h2>'
def Pp(t):return f'<p>{t}</p>'
def UL(items,tag='ul'):return f'<{tag}>'+''.join(f'<li>{i}</li>' for i in items)+f'</{tag}>'
def TAB(rows,head):return '<table><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
def DEM(t):return f'<p><b>Демек: {t}</b></p>'
def PRE(code):return '<pre><code>'+html.escape(code.strip('\n'),quote=False)+'</code></pre>'
def C(t):return f'<code>{html.escape(t,quote=False)}</code>'

# ---------- compile check (real avr-gcc, atmega8) ----------
def verify_c(code,name,fcpu=8000000,keep=False):
    d=tempfile.mkdtemp(prefix='lab_')
    src=f'{d}/main.c';open(src,'w').write(code)
    cmd=['avr-gcc','-mmcu=atmega8','-Os','-Wall',f'-DF_CPU={fcpu}UL','-o',f'{d}/main.elf',src,'-lm']
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode or 'warning' in r.stderr:
        print('COMPILE PROBLEM',name,'\n',r.stderr);
        if r.returncode:raise SystemExit(1)
    subprocess.run(['avr-objcopy','-O','ihex','-R','.eeprom',f'{d}/main.elf',f'{d}/main.hex'],check=True)
    sz=subprocess.run(['avr-size',f'{d}/main.elf'],capture_output=True,text=True).stdout.split('\n')[1].split()
    res={'text':int(sz[0]),'data':int(sz[1]),'bss':int(sz[2]),'hex':open(f'{d}/main.hex').read(),'dir':d}
    print('OK',name,'flash',res['text']+res['data'],'B ram',res['data']+res['bss'],'B')
    return res

# ---------- tiny schematic helpers (classes only) ----------
def W(x1,y1,x2,y2,c='ln'):return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{c}"/>'
def WP(*pts,c='ln'):
    return ''.join(W(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],c) for i in range(len(pts)-1))
def DOT(x,y):return f'<circle cx="{x}" cy="{y}" r="2.5" class="bxa"/>'
def RES(x,y,label='',w=34,h=12):
    """horizontal resistor, left end at (x,y)"""
    return W(x,y,x+5,y)+f'<rect x="{x+5}" y="{y-h/2}" width="{w-10}" height="{h}" class="bx"/>'+W(x+w-5,y,x+w,y)+(T(x+w/2,y-h/2-4,label,'t-s') if label else '')
def RESV(x,y,label='',h=34,w=12,side='r'):
    """vertical resistor, top end at (x,y)"""
    o=W(x,y,x,y+5)+f'<rect x="{x-w/2}" y="{y+5}" width="{w}" height="{h-10}" class="bx"/>'+W(x,y+h-5,x,y+h)
    if label:o+=TL(x+w/2+4,y+h/2+4,label,'t-s')
    return o
def LEDV(x,y,label=''):
    """vertical LED, anode top at (x,y), cathode bottom at (x,y+30)"""
    o=W(x,y,x,y+9)+f'<polygon points="{x-8},{y+9} {x+8},{y+9} {x},{y+21}" class="bx"/>'+W(x-8,y+21,x+8,y+21)+W(x,y+21,x,y+30)
    o+=A(x+9,y+9,x+17,y+3,'lna','hda')+A(x+13,y+15,x+21,y+9,'lna','hda')
    if label:o+=TL(x+14,y+26,label,'t-s')
    return o
def GND(x,y):return W(x,y,x,y+5)+W(x-9,y+5,x+9,y+5)+W(x-6,y+9,x+6,y+9)+W(x-3,y+13,x+3,y+13)
def VCC(x,y,label='+5 В'):return W(x,y,x,y-8)+W(x-7,y-8,x+7,y-8)+T(x,y-13,label,'t-s')
def BTN(x,y,label=''):
    """vertical push button, top at (x,y), bottom at (x,y+30)"""
    o=W(x,y,x,y+9)+f'<circle cx="{x}" cy="{y+9}" r="2" class="bx"/>'+f'<circle cx="{x}" cy="{y+21}" r="2" class="bx"/>'+W(x,y+21,x,y+30)+W(x-9,y+6,x+9,y+3)
    if label:o+=TL(x+13,y+18,label,'t-s')
    return o
def MCU(x,y,w,h,title,left=(),right=(),step=18,top=24):
    """chip box; pins listed top→bottom; returns (svg, {name:(px,py)}) pin tips 10px outside the box"""
    o=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" class="bxa"/>'+T(x+w/2,y+15,title,'t-s t-b')
    pins={}
    for i,n in enumerate(left):
        py=y+top+i*step
        if n:o+=W(x-10,py,x,py)+TL(x+5,py+4,n,'t-s');pins[n]=(x-10,py)
    for i,n in enumerate(right):
        py=y+top+i*step
        if n:o+=W(x+w,py,x+w+10,py)+f'<text x="{x+w-5}" y="{py+4}" text-anchor="end" class="t-s">{n}</text>';pins[n]=(x+w+10,py)
    return o,pins

# ---------- lint + write ----------
def lint(parts):
    for i,p in enumerate(parts):
        assert p.count('class="check"')==1,('check count',i)
        assert p.startswith('<h2>'),i
        assert '<b>Демек' in p or i==len(parts)-1 or i==0,('no Демек',i)
        txt=re.sub(r'<svg.*?</svg>|<figure>.*?</figure>|<pre>.*?</pre>|<aside class="check">.*?</aside>|<table>.*?</table>','',p,flags=re.S)
        for s in re.split(r'(?<=[.!?])\s+',re.sub(r'<[^>]+>',' ',txt)):
            if len(s.split())>25:print('LONG',i,len(s.split()),s[:90])
        for q in re.findall(r'<p>(.*?)</p>',txt,flags=re.S):
            if len(re.split(r'(?<=[.!?])\s+',re.sub(r'<[^>]+>','',q)))>5:print('PARA>4',i,q[:60])
        if 'тоқ' in re.sub(r'<[^>]+>','',p):print('«тоқ» in part',i)

def pack(lid,order,title,parts,fn):
    lint(parts)
    d={"format":"besminut-pack","version":1,"course":course,"lectures":[{"id":lid,"order":order,"title":title,"source":"material","parts":parts,"cards":[]}]}
    json.dump(d,open(f'{OUT}/{fn}','w',encoding='utf-8'),ensure_ascii=False)
    print(fn,len(parts),'parts',os.path.getsize(f'{OUT}/{fn}')//1024,'KB')

def gloss(items):
    p=f'{OUT}/glossary.json'
    g=json.load(open(p,encoding='utf-8')) if os.path.exists(p) else []
    have={x['kk'] for x in g};abbrs={x['abbr'] for x in g if x['abbr']}
    for a,b,c,d in items:
        if a not in have:
            assert not d or d not in abbrs,('abbr dup',d)
            g.append({"kk":a,"ru":b,"en":c,"abbr":d});have.add(a)
            if d:abbrs.add(d)
    json.dump(g,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('glossary',len(g))
