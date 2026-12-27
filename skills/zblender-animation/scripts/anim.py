"""One command: bake, measure, film, compare.   python anim.py path/to/recipe.py [--install]
Writes .work/anims/<NAME>/ : sheet.jpg (look at this first), beats.jpg (the key moments, large), <NAME>.mp4, out/<NAME>.fbx (the deliverable)
--install copies the FBX of a passing clip to the folder the recipe names in INSTALL."""
import ast, glob, json, os, shutil, struct, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.getcwd()
BLENDER=os.environ.get('BLENDER') or next((p for p in ['E:/Blender/blender.exe',shutil.which('blender') or '',*sorted(glob.glob('C:/Program Files/Blender Foundation/*/blender.exe'),reverse=True),'/Applications/Blender.app/Contents/MacOS/Blender'] if p and os.path.exists(p)),None) or sys.exit('Blender not found: set the BLENDER environment variable to its path')
recipe=os.path.abspath(sys.argv[1]); t0=time.time(); spec={}
for n in ast.parse(open(recipe,encoding='utf8').read()).body:
    if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name):
        try: spec[n.targets[0].id]=eval(compile(ast.Expression(n.value),'recipe','eval'),{'__builtins__':{'round':round,'dict':dict}},dict(spec))
        except Exception: pass   # built by a helper: only Blender needs it
for k in ('NAME','LENGTH','BEATS'):
    if k not in spec: sys.exit(f'The recipe needs a plain {k} = ... at the top')
NAME,LEN,BEATS=spec['NAME'],spec['LENGTH'],spec['BEATS']; FPS=30; W=os.path.join(ROOT,'.work','anims',NAME)
for d in ('out','before','frames'): os.makedirs(os.path.join(W,d),exist_ok=True)
new=os.path.join(W,NAME+'.clip'); old=os.path.join(W,'before',NAME+'.clip')   # .clip is only for the pictures
if os.path.exists(new): shutil.copy(new,old)
def blender(*a):
    p=subprocess.run([BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',os.path.join(HERE,'inside.py'),'--',*a],stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=280)
    if p.returncode:
        L=[l for l in (p.stdout+p.stderr).split('\n') if l.strip()]; r=[l for l in L if l.startswith('RECIPE')]; raise SystemExit('\n'.join(r) if r else 'BLENDER FAILED\n'+'\n'.join(L[-18:]))
blender('bake',recipe,W)
shutil.rmtree(os.path.join(W,'frames'),ignore_errors=True); fr=os.path.join(W,'frames'); os.makedirs(fr); M=json.load(open(os.path.join(W,'measure.json'))); N=M['frames']
def film(p,r,out,view,frames): return ('film',p,r,out,view,*( [','.join(map(str,frames))] if frames else []))
jobs=[film(new,recipe,fr,'front',range(0,N,2)),film(new,recipe,fr,'front',range(1,N,2)),film(new,recipe,fr,'side',range(0,N,2))]
if spec.get('CLOSE'): jobs.append(film(new,recipe,fr,'close',None))
if os.path.exists(old):
    n_old=struct.unpack_from('<i',open(old,'rb').read(8),4)[0]; pick_old=[round(k*(n_old-1)/9) for k in range(10)]; jobs.append(film(old,'-',os.path.join(W,'before'),'front',pick_old))
with ThreadPoolExecutor(4) as pool:
    for j in [pool.submit(blender,*j) for j in jobs]: j.result()
# ---- the numbers ----
if M['style']: print('style '+'  '.join(f'{k} {v}' for k,v in M['style'].items()))
bad=[]
def fix(text): bad.append(text); print('FIX   '+text)
for k,(over,v,t,lim,unit) in sorted(M['worst'].items(),key=lambda q:-q[1][0]/max(q[1][3],.1)): fix(f'{k}: {v:.1f} {unit} at {t:.2f} s (up to {lim} is fine)')
if M['long']>max(3,N*.2): fix(f"a leg is pulled straight in {M['long']} frames: the hips are too high or too far from the foot")
open(os.path.join(W,'where.txt'),'w',encoding='utf8').write('\n'.join(M.get('where',[])))
cv=M['curves'][0]; peak={b:max(v) for b,v in cv.items()}
if not bad: print('ok    joints, feet, balance, furniture, beginning and end')
for a in M['asked'][:4]: print('NOTE  the recipe asks more than an arm can do, and got less: '+a)
if min(M['twins'])<3 and max(peak['L_Hand'],peak['R_Hand'])>.25: print('NOTE  both hands do the same thing in mirror image all the time: let one lead by .05 to .15 s or give it its own job')
for b in ('L_Hand','R_Hand'):
    v=cv[b]; hills=sorted((max(v[i:i+15]) for i in range(0,len(v),15)),reverse=True); k=v.index(max(v))
    if hills[0]>1.6 and hills[0]>2.2*max(peak['C_Head'],hills[min(3,len(hills)-1)],.45): print(f"NOTE  the {'left' if b[0]=='L' else 'right'} hand darts at {k/FPS:.2f} s ({hills[0]:.1f} m/s, much faster than all else): on purpose? If not, give that move .15 s more or a key on the way")
if len(BEATS)>10: print(f'NOTE  {len(BEATS)} beats: only the first 10 get pictures. Usually it also means the clip tries to say too much: cut a beat')
if BEATS[-1][0]>LEN: fix('a beat lies after LENGTH')
# ---- the sheet ----
F=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',15) if os.name=='nt' else ImageFont.load_default(15); CW,CH=210,280; C=10
def pic(view,f):
    if view=='side': f-=f%2
    return Image.open(os.path.join(fr,f'{view}_{min(N-1 if view!="side" else (N-1)//2*2,max(0,f)):04d}.jpg')).convert('RGB')
def strip(ims,labels,title):
    s=Image.new('RGB',(CW*C,CH+22),'#222'); d=ImageDraw.Draw(s); d.text((6,2),title,fill='white',font=F)
    for i,(im,l) in enumerate(zip(ims,labels)):
        s.paste(im.resize((CW,CH),Image.LANCZOS),(i*CW,22)); d.rectangle((i*CW,22,i*CW+8+d.textlength(l,F),41),fill='#222'); d.text((i*CW+4,23),l,fill='white',font=F)
    return s
bf=[(min(N-1,round(t*FPS)),l) for t,l in BEATS]; many=sorted(set([f for f,_ in bf][:10])); free=[round(k*(N-1)/40) for k in range(41)]
while len(many)<min(C,N):   # fill the widest gaps so that the row always reads as one movement
    g=max(range(len(many)-1),key=lambda i:many[i+1]-many[i]) if len(many)>1 else 0; q=(many[g]+(many[g+1] if len(many)>1 else N-1))//2
    if q in many: break
    many=sorted(many+[q])
name={f:l for f,l in bf}; lab=[f'{f/FPS:.2f}' for f in many]; rows=[]
if os.path.exists(old): rows.append(strip([Image.open(os.path.join(W,'before',f'front_{f:04d}.jpg')).convert('RGB') for f in pick_old],[f'{f/FPS:.2f}' for f in pick_old],'BEFORE: the previous pass'))
rows.append(strip([pic('front',f) for f in many],lab,'FRONT  the beats and what lies between them')); rows.append(strip([pic('side',f) for f in many],lab,'SIDE  the same moments'))
tot=[sum(cv[b][k]*w for b,w in (('L_Hand',1),('R_Hand',1),('C_Head',1.5),('C_Hips',2))) for k in range(N-1)]; best=max(range(max(1,N-20)),key=lambda k:sum(tot[k:k+20])); fast=[min(N-1,best+2*k) for k in range(C)]; rows.append(strip([pic('front',f) for f in fast],[f'{f/FPS:.2f}' for f in fast],'THE FASTEST STRETCH, 15 pictures a second: does the weight move first, do the hands travel in arcs?'))
g=Image.new('RGB',(CW*C,190),'white'); d=ImageDraw.Draw(g); d.text((6,3),'SPEED over time. Hills = moves, flat = holds. Good acting has uneven hills with holds between them; one colour leads, the others follow.',fill='black',font=F); top=max(.6,max(peak.values())); X=lambda k:40+k*(CW*C-60)/max(1,N-1); Y=lambda v:180-v/top*140
for t,l in BEATS: x=X(t*FPS); d.line((x,24,x,182),fill='#ccc'); d.text((x+3,22),l[:22],fill='#777',font=F)
for b,col,l in (('C_Hips','#222','hips'),('C_Head','#d08000','head'),('L_Hand','#2060d0','left hand'),('R_Hand','#d02040','right hand')): d.line([(X(k),Y(v)) for k,v in enumerate(cv[b])],fill=col,width=3); d.text((44+['hips','head','left hand','right hand'].index(l)*90,42),l,fill=col,font=F)
rows.append(g); cl=sorted(glob.glob(os.path.join(fr,'close*.jpg')))
if cl:
    s=Image.new('RGB',(CW*C,420),'#222'); d=ImageDraw.Draw(s)
    for i,p in enumerate(cl): s.paste(Image.open(p).convert('RGB').resize((420,420),Image.LANCZOS),(i*420,0)); d.text((i*420+5,4),f"CLOSE {spec['CLOSE'][i][0]} {spec['CLOSE'][i][1]}",fill='black',font=F)
    rows.append(s)
S=Image.new('RGB',(CW*C,sum(r.height for r in rows))); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height
n=1
while os.path.exists(os.path.join(W,f'sheet{n}.jpg')): n+=1
S.save(os.path.join(W,f'sheet{n}.jpg'),quality=90); shutil.copy(os.path.join(W,f'sheet{n}.jpg'),os.path.join(W,'sheet.jpg'))
big=bf[:10]; B=Image.new('RGB',(5*400,-(-len(big)//5)*533)); d=ImageDraw.Draw(B)
for i,(f,l) in enumerate(big): x,y=i%5*400,i//5*533; B.paste(pic('front',f).resize((400,533),Image.LANCZOS),(x,y)); d.rectangle((x,y,x+14+d.textlength(f'{f/FPS:.2f} {l}',F),y+22),fill='#222'); d.text((x+6,y+3),f'{f/FPS:.2f} {l}',fill='white',font=F)
B.save(os.path.join(W,'beats.jpg'),quality=90)
if shutil.which('ffmpeg'):
    loops=['-stream_loop','2'] if spec.get('LOOP') and spec['LOOP'][0]==0 else []; subprocess.run(['ffmpeg','-y','-loglevel','error',*loops,'-framerate',str(FPS),'-i',os.path.join(fr,'front_%04d.jpg'),'-pix_fmt','yuv420p','-crf','20',os.path.join(W,NAME+'.mp4')],stdin=subprocess.DEVNULL)
print(f"\nPass {n}, {time.time()-t0:.0f} s. {'NUMBERS OK' if not bad else str(len(bad))+' TO FIX'}. Now open {W}/sheet.jpg, then beats.jpg, and judge them with your own eyes.".replace('\\','/'))
if '--install' in sys.argv:
    if bad: sys.exit('Not installed: fix the points above first')
    if 'INSTALL' not in spec: sys.exit("Not installed: name a folder in the recipe, INSTALL = 'path/from/the/project'")
    to=os.path.join(ROOT,spec['INSTALL']); os.makedirs(to,exist_ok=True)
    for f in glob.glob(os.path.join(W,'out','*.fbx')): shutil.copy(f,to)
    print('INSTALLED in',to)
