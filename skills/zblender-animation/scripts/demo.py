"""The demonstration video: several example clips on the two dolls, lit in EEVEE, captioned.   python demo.py <folder for demo.mp4 and demo.gif>
Needs what anim.py needs (Blender, Pillow, ffmpeg). Takes a few minutes."""
import os, sys, json, math, glob, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); EXAMPLES=os.path.join(os.path.dirname(HERE),'examples'); FPS=30
# the same action as a first try: one key for each thing that happens, only the arms
STIFF='''from moves import *
NAME='stiff'; LENGTH=6.6; CAST='f'
BEATS=[(0,'stands'),(.8,'wave'),(3.05,'arm down'),(3.55,'fists'),(4.05,'down'),(4.75,'hip'),(6.6,'stands')]
def build():
    a=Act()
    a.hand('R',.2); a.hand('R',.76,on='me',at=(.38,.24,1.48),fingers=(.25,.3,1),palm=(0,1,0),curl=.05,elbow=(1,-.1,-.4)); a.hand('R',2.3); a.hand('R',3.0,'rest')
    a.hand('LR',3.2); a.hand('LR',3.55,'fist'); a.hand('LR',3.9,'rest'); a.hand('L',4.2); a.hand('L',4.6,'hip'); a.hand('L',5.95); a.hand('L',6.45,'rest')
    return a
'''
# clip, from, to (seconds), camera from, looking at, lens, caption, width. The camera drifts a little and follows a walk.
FRONT=((1.55,3.7,1.32),(0,.05,.86),62)
SHOTS=[('stiff',.4,5.8,((1.5,3.9,1.3),(0,.3,.80),49),'Before: one key for each event',640),
       ('missed_bus',.4,5.8,((1.5,3.9,1.3),(0,.3,.80),49),'After: the zblender-animation skill',640),
       ('called_behind',.6,5.6,((1.7,4.2,1.35),(0,.1,.84),58),'called_behind',1280),
       ('high_five',.3,4.2,((4.3,1.1,1.35),(0,0,.82),56),'high_five  (two people)',1280),
       ('vending_buy',3.3,7.9,((4.0,-1.8,1.55),(-.05,.35,.88),50),'vending_buy',1280),
       ('idle_sporty',2.0,6.2,((1.6,4.4,1.4),(0,0,.86),55),'idle_sporty',1280),
       ('give_letter',1.5,6.0,((4.1,1.2,1.35),(0,0,.84),56),'give_letter  (two people)',1280)]
BLENDER=os.environ.get('BLENDER') or next((p for p in ['E:/Blender/blender.exe',shutil.which('blender') or '',*sorted(glob.glob('C:/Program Files/Blender Foundation/*/blender.exe'),reverse=True),'/Applications/Blender.app/Contents/MacOS/Blender'] if p and os.path.exists(p)),None)

def run(*args,cwd):
    p=subprocess.run([BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',*args],cwd=cwd,stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding='utf8',errors='replace',env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
    if p.returncode: sys.exit((p.stdout+p.stderr)[-3000:])

# ---- inside Blender: one shot ----
def shot(recipe,clip,out,spec):
    import bpy
    sys.path.insert(0,HERE); argv=sys.argv; sys.argv=['x','--','demo']; import inside, body; sys.argv=argv
    from body import V, turn
    name,t0,t1,(eye,aim,lens),_,width=json.loads(spec)
    m=inside.recipe(recipe); body.clear(); frames,_=inside.load(clip); cast=getattr(m,'CAST','f')[:len(frames[0])]; ds=[body.Doll(k) for k in cast]; inside.place(ds,frames); inside.furnish(m,ds,'side'); sc=bpy.context.scene
    def surface(name_,colour,rough,metal=0):
        q=bpy.data.materials.new(name_); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=colour; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return q
    lin=lambda c:[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
    for o in sc.objects:   # furniture and held things come as flat workbench pictures: give them real materials and soft edges
        if o.type!='MESH' or not o.data.materials or not o.data.materials[0] or not o.data.materials[0].name.startswith('p'): continue
        img=next((n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'),None)
        if not img: continue
        o.data.materials[0]=surface('soft',lin(list(img.pixels[:3])),.45)
        size=min(abs(a*b) for a,b in zip(o.dimensions,(1,1,1)))
        if size>.004: b=o.modifiers.new('b','BEVEL'); b.width=min(.012,size*.25); b.segments=3; b.limit_method='ANGLE'
    # the dolls carry only pictures (enough for the workbench): give them soft, slightly self-lit materials
    for k,d in enumerate(ds):
        for o in d.meshes:
            for i,old in enumerate(o.data.materials):
                img=next((n.image for n in old.node_tree.nodes if n.type=='TEX_IMAGE'),None)
                q=surface(old.name,(.8,.8,.8,1),.6); o.data.materials[i]=q
                if not img: continue
                t=q.node_tree; b=t.nodes['Principled BSDF']; tex=t.nodes.new('ShaderNodeTexImage'); tex.image=img; col=tex.outputs['Color']
                if k and cast[1]==cast[0] and any(w in old.name for w in ('CLOTH','HAIR','hair','sock')):   # two of one kind: the second one's clothes and hair turn half round the colour wheel
                    h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=0.0; t.links.new(col,h.inputs['Color']); col=h.outputs['Color']
                dim=t.nodes.new('ShaderNodeHueSaturation'); dim.inputs['Value'].default_value=.62; t.links.new(col,dim.inputs['Color'])
                t.links.new(dim.outputs['Color'],b.inputs['Base Color']); t.links.new(col,b.inputs['Emission Color']); t.links.new(tex.outputs['Alpha'],b.inputs['Alpha'])
                b.inputs['Emission Strength'].default_value=.32; b.inputs['Specular IOR Level'].default_value=.15
    bpy.ops.mesh.primitive_plane_add(size=60); floor=bpy.context.object; floor.data.materials.append(surface('floor',(.42,.34,.28,1),.6))
    for i in range(-12,13):   # thin boards: something to judge movement against
        bpy.ops.mesh.primitive_plane_add(size=1,location=(i*.55,0,.0006)); p=bpy.context.object; p.scale=(.008,60,1); p.data.materials.append(surface('gap',(.30,.24,.20,1),.65))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; g=w.node_tree.nodes['Background'].inputs; g[0].default_value=(.50,.62,.80,1); g[1].default_value=.55
    def sun(energy,colour,rx,rz,soft):
        l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sc.collection.objects.link(l); l.data.energy,l.data.color,l.data.angle=energy,colour,soft; l.rotation_euler=(math.radians(rx),0,math.radians(rz))
    azimuth=math.degrees(math.atan2(-eye[0],eye[1]))   # lights keep their place beside the camera
    sun(2.0,(1,.93,.84),52,azimuth+145,.25); sun(.7,(.75,.83,1),68,azimuth-130,.5); sun(1.6,(1,.98,.95),55,azimuth+20,.1)
    sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.15
    sc.render.resolution_x,sc.render.resolution_y=width,720; sc.render.image_settings.file_format='PNG'
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
    cam.data.lens=lens; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=24
    mid=inside.follow(frames); tall=max(d.at['C_Head'].z for d in ds)-1.39; n=round((t1-t0)*FPS)
    for i in range(n):
        f=min(len(frames)-1,round(t0*FPS)+i); sc.frame_set(f); u=i/max(1,n-1); e=turn(0,-5+10*u)@V(eye)*(1.03-.06*u)
        e.z=eye[2]; follow_=mid[f] if len(ds)==1 else V((0,0,0))
        inside.look(cam,follow_+e+V((0,0,tall*.8)),follow_+V(aim)+V((0,0,tall*.5)))
        sc.render.filepath=os.path.join(out,f'{i:04d}.png'); bpy.ops.render.render(write_still=True)

# ---- outside: bake, render, caption, join ----
def main(out):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(out,exist_ok=True)
    font=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s) if os.name=='nt' else ImageFont.load_default(s)
    with tempfile.TemporaryDirectory() as work:
        open(os.path.join(work,'stiff.py'),'w').write(STIFF)
        path=lambda n:os.path.join(work if n=='stiff' else EXAMPLES,n+'.py')
        for n in {s[0] for s in SHOTS}:
            w=os.path.join(work,n); os.makedirs(os.path.join(w,'out'),exist_ok=True); run(os.path.join(HERE,'inside.py'),'--','bake',path(n),w,cwd=work)
        def render(k):
            s=SHOTS[k]; d=os.path.join(work,f'shot{k}'); os.makedirs(d)
            run(os.path.abspath(__file__),'--',path(s[0]),os.path.join(work,s[0],s[0]+'.clip'),d,json.dumps([s[0],s[1],s[2],s[3],s[4],s[5]]),cwd=work); print('rendered',s[0],flush=True)
        with ThreadPoolExecutor(3) as pool: list(pool.map(render,range(len(SHOTS))))
        joined=os.path.join(work,'all'); os.makedirs(joined); count=0
        def caption(im,text,x=24):
            d=ImageDraw.Draw(im,'RGBA'); F=font(24); w=d.textlength(text,F)
            d.rounded_rectangle((x,im.height-66,x+w+36,im.height-22),22,fill=(20,24,36,190)); d.text((x+18,im.height-44),text,fill='white',font=F,anchor='lm')
        k=0
        while k<len(SHOTS):
            pair=SHOTS[k][5]<1280; ks=[k,k+1] if pair else [k]
            for i in range(len(glob.glob(os.path.join(work,f'shot{k}','*.png')))):
                im=Image.new('RGB',(1280,720))
                for col,j in enumerate(ks):
                    part=Image.open(os.path.join(work,f'shot{j}',f'{i:04d}.png')).convert('RGB'); caption(part,SHOTS[j][4]); im.paste(part,(col*640,0))
                if pair: ImageDraw.Draw(im).rectangle((638,0,641,720),fill=(245,240,232))
                im.save(os.path.join(joined,f'{count:05d}.png')); count+=1
            k+=len(ks)
        mp4=os.path.join(out,'demo.mp4'); ff=lambda *a:subprocess.run(['ffmpeg','-y','-loglevel','error',*a],check=True,stdin=subprocess.DEVNULL)
        ff('-framerate',str(FPS),'-i',os.path.join(joined,'%05d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','22','-preset','slow','-movflags','+faststart',mp4)
        ff('-i',mp4,'-vf','fps=10,scale=420:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle','-loop','0',os.path.join(out,'demo.gif'))
    for f in ('demo.mp4','demo.gif'): print(f,os.path.getsize(os.path.join(out,f)),'bytes,',count/FPS,'s')

if __name__=='__main__':
    if '--' in sys.argv: shot(*sys.argv[sys.argv.index('--')+1:])
    else: main(os.path.abspath(sys.argv[1]))
