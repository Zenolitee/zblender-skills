"""Runs inside Blender. bake <recipe> <work>: key tables -> <NAME>.clip, out/<NAME>.fbx, measure.json   |   film <clip> <recipe or -> <dir> <view>: pictures of every frame, from the exported file"""
import bpy, sys, os, json, math, struct, importlib.util
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import body
from body import V, FPS, ALL, Doll, turn, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
MODE,A1=sys.argv[sys.argv.index('--')+1],sys.argv[sys.argv.index('--')+2:]
def recipe(p):
    s=importlib.util.spec_from_file_location('recipe',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def clip_of(m):
    acts=m.build(); acts=list(acts) if isinstance(acts,(tuple,list)) else [acts]; loop=getattr(m,'LOOP',None); c=dict(name=m.NAME,len=m.LENGTH,**getattr(m,'PAIR',{}))
    if loop: c['loop']=loop
    for k,a in zip('AB',acts): c[k]=a.keys(m.LENGTH,loop)
    return c,acts
# ---- the baked clip, what the pictures are made from ----
def export(clip,data,p):
    """Little-endian: 'CLIP', frames, fps, people, loop from/to; per frame per person: root, hips, feet, hand anchors, face, level, quaternions as int16 (y up, left-handed)."""
    names=['none','Yhips','Yspine','Ychest','Yhead','YL','YR','head','Yla','Yra','Yls','Yrs']; U=lambda v:(v.x,v.z,v.y)
    out=bytearray(b'CLIP'+struct.pack('<iiiff',len(data),FPS,len(data[0]),*clip.get('loop',(-1,-1)))+struct.pack('<3f',*U(V(clip.get('spot',(0,.1,.008)))))+struct.pack('<f',clip.get('lead',.5)))
    for fr in data:
        for x in fr:
            O,G=x['root']; q=G.to_quaternion(); yaw=math.degrees(-2*math.atan2(q.z,q.w)); out+=struct.pack('<4f',O.x,0,O.y,yaw); out+=struct.pack('<3f',*U(x['hip']))
            for f in x['feet']: out+=struct.pack('<3f',*U(f))
            for name,w,h in x['hands']: out+=struct.pack('<Bf3f',names.index(name) if name in names else 0,w if name in names else 0,*U(h))
            out+=struct.pack('<5f',*x['face'],x['level'],x['meet']); Gi=G.inverted().to_quaternion()
            for n in ALL: r=Gi@x['R'][n]; out+=struct.pack('<4h',*(round(max(-1,min(1,k))*32767) for k in (-r.x,-r.z,-r.y,r.w)))
    open(p,'wb').write(out)
def load(p):
    b=open(p,'rb').read(); n,fps,people,a,z=struct.unpack_from('<iiiff',b,4); o=40; W=lambda t:V((t[0],t[2],t[1])); fr=[]
    for f in range(n):
        row=[]
        for k in range(people):
            h=struct.unpack_from('<4f',b,o); hip=W(struct.unpack_from('<3f',b,o+16)); feet=[W(struct.unpack_from('<3f',b,o+28+12*i)) for i in (0,1)]; o+=52+34; face=struct.unpack_from('<5f',b,o)[:3]; o+=20; q={}
            for j in ALL: x,y,zz,w=struct.unpack_from('<4h',b,o); o+=8; r=Quaternion((w,-x,-zz,-y)); r.normalize(); q[j]=r
            row.append((V((h[0],h[2],0)),h[3],hip,feet,q,face))
        fr.append(row)
    return fr,(a,z)
# ---- measuring ----
def solid(d,arms=False):
    dg=bpy.context.evaluated_depsgraph_get(); vs=[]; fs=[]
    for o in d.meshes:
        if 'Hair' in o.name: continue
        if o.name not in d.__dict__.setdefault('arm',{}):
            names={g.index:g.name for g in o.vertex_groups}; d.arm[o.name]={v.index for v in o.data.vertices if sum(g.weight for g in v.groups if any(k in names[g.group] for k in ('Arm','Hand','Thumb','Index','Middle','Ring','Little','Shoulder','Sleeve')))>.25}
        arm=set() if arms else d.arm[o.name]; e=o.evaluated_get(dg); m=e.to_mesh(); b=len(vs); vs+=[e.matrix_world@v.co for v in m.vertices]; fs+=[tuple(b+i for i in p.vertices) for p in m.polygons if not any(i in arm for i in p.vertices)]; e.to_mesh_clear()
    return vs,fs
def deep(tree,p):
    n=0
    for w in (V((1,.1,.05)),V((-1,.07,.1)),V((.1,1,.03)),V((.05,-1,.08)),V((.04,.06,1))):
        h=tree.ray_cast(p,w.normalized(),1.0); n+=bool(h[0] and h[1].dot(w)>0)
    return (tree.find_nearest(p)[0]-p).length*100 if n>=4 else 0
MASS={'C_Hips':.18,'C_Spine':.14,'C_UpperChest':.20,'C_Head':.08,'L_LowerArm':.03,'R_LowerArm':.03,'L_Hand':.02,'R_Hand':.02,'L_UpperArm':.02,'R_UpperArm':.02,'L_LowerLeg':.10,'R_LowerLeg':.10,'L_Foot':.03,'R_Foot':.03}
def measure(m,clip,data,ds,acts):
    n=len(data); worst={}; room=getattr(m,'ROOM',[]); hits=getattr(m,'HITS',[]); loop=clip.get('loop'); wn=['left','right']; two=len(ds)>1; curves=[]; out={}
    def note(k,v,lim,t,unit=''):
        if v>lim and v-lim>worst.get(k,(0,))[0]: worst[k]=(v-lim,v,t,lim,unit)
    cc=[clip['A']]+([clip['B']] if two else [])
    for i,(d,c) in enumerate(zip(ds,cc)):
        who=('A ' if i==0 else 'B ') if two else ''; P=[fr[i]['P'] for fr in data]; R=[fr[i]['R'] for fr in data]; s=d.s; last={}
        for f in range(n):
            t=f/FPS; d.P=P[f]; d.R={k:q.to_matrix() for k,q in R[f].items()}; p=P[f]
            for side in 'LR':
                S,E,H=(p[side+x] for x in ('_UpperArm','_LowerArm','_Hand')); own=-1 if side=='L' else 1; fore=(H-E).normalized(); h=(E-S).normalized().cross(fore); w3=d.wrist_of(own,fore,h.normalized() if h.length>1e-4 else V((0,0,own)),d.R[side+'_Hand']); nm=who+wn[side=='R']
                note(nm+' wrist bent',abs(w3[0]),65,t,'deg'); note(nm+' wrist bent sideways',abs(w3[1]),28,t,'deg'); note(nm+' forearm twisted',abs(w3[2]),80,t,'deg'); note(nm+' elbow folded',180-math.degrees((S-E).angle(H-E)),154,t,'deg')
                if H.z<S.z-.05*s: note(nm+' elbow higher than the shoulder like a wing',(E.z-S.z)*100,2,t,'cm')
                if side in last: j=[abs(a-b) for a,b in zip(w3,last[side])]; note(nm+' wrist snaps in one frame',max(min(q,360-q) for q in j),18,t,'deg')
                last[side]=w3; U,K,F=(p[side+x] for x in ('_UpperLeg','_LowerLeg','_Foot')); note(nm+' knee folded',180-math.degrees((U-K).angle(F-K)),150,t,'deg')
        # speeds, for the eye and for the pops
        sp={}
        for b in ('C_Head','L_Hand','R_Hand','C_Hips'):
            q=[x[b] for x in P]; v=[(q[k+1]-q[k])*FPS for k in range(n-1)]; sp[b]=[round(x.length,3) for x in v]; lim={'C_Head':26,'C_Hips':22}.get(b,75)
            for k in range(len(v)-1):
                t=(k+1)/FPS
                if not any(abs(t-h)<.1 for h in hits): note(who+{'C_Head':'head','L_Hand':'left hand','R_Hand':'right hand','C_Hips':'hips'}[b]+' jerks',(v[k+1]-v[k]).length*FPS,lim,t,'m/s2')
        curves.append(sp)
        # feet
        air=0
        for side in 'LR':
            q=[x[side+'_ToeBase'] for x in P]; a=[x[side+'_Foot'] for x in P]; z0=d.at[side+'_ToeBase'].z; za=d.at[side+'_Foot'].z; run=0; t0=0
            for k in range(n-1):
                down=q[k].z<z0+.004 and q[k+1].z<z0+.004
                step=(q[k+1].xy-q[k].xy).length*1000 if down else 0; run=run+step if down else 0; note(who+wn[side=='R']+' foot slides while it is down',step,6.5,k/FPS,'mm a frame'); note(who+wn[side=='R']+' foot in the floor',(z0-q[k].z)*100,1.5,k/FPS,'cm')
        for k in range(n):
            up=min(P[k][s_+b].z-d.at[s_+b].z for s_ in 'LR' for b in ('_ToeBase','_Foot')); air=air+1 if up>.02 and P[k]['C_Hips'].z>.62*s else 0
            if not getattr(m,'JUMPS',False): note(who+'both feet off the floor (JUMPS = True if it is a jump)',air/FPS,.06,k/FPS,'s')
        # weight over the feet when standing about
        seat=[(a.seat if hasattr(a,'seat') else None) for a in acts][i] if i<len(acts) else None; walks=acts[i].walks
        for k in range(1,n-1):
            t=k/FPS; p=P[k]
            if p['C_Hips'].z<.80*d.at['C_Hips'].z or sp['C_Hips'][k-1]>.10 or any(a-.2<t<b+.6 for a,b in walks) or getattr(m,'LEANS',False): continue
            com=V((0,0,0)); 
            for b,w in MASS.items(): com+=p[b]*w
            fl=[p[s_+'_ToeBase'].xy for s_ in 'LR' if p[s_+'_ToeBase'].z<d.at[s_+'_ToeBase'].z+.012]
            fl+=[x.xy for s_ in 'LR' for x in [p[s_+'_Foot']] if p[s_+'_ToeBase'].z<d.at[s_+'_ToeBase'].z+.012]
            if not fl: continue
            c2=com.xy; best=min(((c2-(a.lerp(b,min(1,max(0,(c2-a).dot(b-a)/max(1e-6,(b-a).length_squared)))))).length for a in fl for b in fl),default=0); note(who+'would fall over: weight outside the feet',best*100,11,t,'cm')
        # still as a statue
        run=0
        for k in range(n-1):
            run=run+1 if max(sp[b][k] for b in ('C_Head','L_Hand','R_Hand'))<.004 else 0; note(who+'stands like a statue: nothing moves at all',run/FPS,.7,k/FPS,'s')
        # beginning, end, loop
        rest=getattr(m,'ENDS',('stand','stand'))
        for e,(k,what) in enumerate(((0,rest[0]),(n-1,rest[1]))):
            if what!='stand': continue
            Gi=Matrix(data[k][i]['root'][1]).inverted(); O=data[k][i]['root'][0]
            for s_,o in (('L',-1),('R',1)):
                off=(Gi@(P[k][s_+'_Hand']-O)-V((o*.205,-.02,.86))*s).length*100; note(who+('starts' if e==0 else 'ends')+' away from the relaxed standing pose ('+wn[s_=='R']+' hand)',off,9,k/FPS,'cm')
        if loop:
            a,b=(round(x*FPS) for x in loop); a=min(a,n-1); b=min(b,n-1); g,far=max(((P[a][j]-P[b][j]).length,j) for j in P[a]); note(who+f'loop does not close: at its end this is elsewhere: {far}',g*100,1.0,b/FPS,'cm')
            if a>0 or b<n-1: v=max(((P[min(a+1,n-1)][j]-P[a][j])-(P[b][j]-P[b-1][j])).length for j in P[a])*FPS; note(who+'loop kinks: speed at the seam differs',v,.25,b/FPS,'m/s')
        if seat: out['seat']=seat
        # both hands the same
        w=0
        for k in range(0,n,3):
            Gi=Matrix(data[k][i]['root'][1]).inverted(); O=data[k][i]['root'][0]; l=Gi@(P[k]['L_Hand']-O); r=Gi@(P[k]['R_Hand']-O); w+=(V((-l.x,l.y,l.z))-r).length
        out['twins']=out.get('twins',[])+[round(w/len(range(0,n,3))*100,1)]
    for t,h,p in getattr(m,'TOUCH',[]):
        f=min(n-1,round(t*FPS)); i=1 if h[0]=='B' else 0; x=data[f][i]['P']; h=h[-1]; p=V(p); g=min((x[f'{h}_{b}3']+(x[f'{h}_{b}3']-x[f'{h}_{b}2']).normalized()*.018*ds[i].s-p).length for b in ('Index','Middle')); g=min(g,(x[h+'_Hand'].lerp(x[h+'_Middle1'],.7)-p).length-.02); w=x[f'{h}_Index3']+(x[f'{h}_Index3']-x[f'{h}_Index2']).normalized()*.018*ds[i].s; note(f"{wn[h=='R']} hand misses the TOUCH point of {t} s; its index fingertip is at ({w.x:.2f}, {w.y:.2f}, {w.z:.2f}), off by",g*100,3,t,'cm')
    out['where']=[]
    for t,l in m.BEATS:
        f=min(n-1,round(t*FPS)); out['where'].append(f'{t:.2f} {l}: '+' | '.join(('AB'[i]+' ' if two else '')+'  '.join('%s(%.2f,%.2f,%.2f)'%(w,*q) for w,q in (('head',x['C_Head']),('shoulderL',x['L_UpperArm']),('shoulderR',x['R_UpperArm']),('palmL',x['L_Hand'].lerp(x['L_Middle1'],.7)),('palmR',x['R_Hand'].lerp(x['R_Middle1'],.7)))) for i,x in enumerate(r['P'] for r in data[f])))
    # through furniture, through people: with the real mesh, a few times a second
    out['worst']={k:v for k,v in worst.items()}; return out,curves,note,worst
def meshes(m,data,ds,note,worst,acts):
    """needs the doll posed from the file"""
    sc=bpy.context.scene; n=len(data); wn=['left','right']; room=getattr(m,'ROOM',[]); every=max(3,round(n/45)); seat=next((a.seat for a in acts if hasattr(a,'seat')),None); seatbox=next((b for b in room if b['name']=='seat'),None)
    for f in range(0,n,every):
        t=f/FPS; sc.frame_set(f); g=[solid(d) for d in ds]; full=[solid(d,True)[0] for d in ds]; trees=[BVHTree.FromPolygons(*x) for x in g]
        for i,d in enumerate(ds):
            x=data[f][i]['P']; who=('A ' if i==0 else 'B ') if len(ds)>1 else ''
            for side in 'LR':
                for pn,p in {'palm':x[side+'_Hand'].lerp(x[side+'_Middle1'],.7),'wrist':x[side+'_Hand'],'fingers':x[side+'_Middle3'],'forearm':x[side+'_Hand'].lerp(x[side+'_LowerArm'],.5)}.items():
                    for j,tr in enumerate(trees): note(f"{who}{wn[side=='R']} {pn} inside {'the body' if i==j else 'the other one'}",deep(tr,p),1.0,t,'cm')
            for b in room:
                if 'swing' in b: continue
                c=V(b['at']); s=V(b['size']); lo=c-V((s.x/2,s.y/2,0)); hi=c+V((s.x/2,s.y/2,s.z)); q=0
                for v in full[i]:
                    if lo.x<v.x<hi.x and lo.y<v.y<hi.y and lo.z<v.z<hi.z: q=max(q,min(v.x-lo.x,hi.x-v.x,v.y-lo.y,hi.y-v.y,hi.z-v.z))
                note(f"{who}goes through the {b['name']}",q*100,3.0,t,'cm')
            if i==0 and seat and seatbox and seat[0]+.1<t<(seat[1] or 1e9):
                c=V(seatbox['at']); s=V(seatbox['size']); top=c.z+s.z; low=min((v.z for v in full[0] if abs(v.x-c.x)<s.x/2 and abs(v.y-c.y)<s.y/2 and v.z>top-.1),default=9); note('sits in the air above the seat',(low-top)*100,1.5,t,'cm')
def place(ds,frames):
    for d in ds: d.rig.animation_data_clear()
    for f,row in enumerate(frames):
        for d,x in zip(ds,row): d.show(x,f)
def furnish(m,ds,view='side'):
    def cube(b):
        bpy.ops.mesh.primitive_cube_add(size=1,location=V(b['at'])+V((0,0,b['size'][2]/2))); o=bpy.context.object; o.scale=b['size']; paint(o,b['colour']); return o
    room=getattr(m,'ROOM',[]) if m else []; ahead=lambda b:b['at'][1]+b['size'][1]/2>.25; tall=any(ahead(b) and b['at'][2]+b['size'][2]>.85 for b in room)
    for b in room:
        if view!='side' and tall and ahead(b): continue # would stand between the camera and the person; SIDE shows it
        o=cube(b)
        if 'swing' in b:
            (hx,hy),ks=b['swing']; bpy.ops.object.empty_add(location=(hx,hy,0)); e=bpy.context.object; o.parent=e; o.matrix_parent_inverse=Matrix.Translation((-hx,-hy,0))
            for t,deg in ks: e.rotation_euler.z=math.radians(deg); e.keyframe_insert('rotation_euler',frame=round(t*FPS))
    for h in getattr(m,'HOLDS',[]) if m else []:   # (hand, thing, from, to)
        h=tuple(h)+(0,1e9)[len(h)-2:]; who=ds[1] if h[0][0]=='B' and len(ds)>1 else ds[0]; s=h[0][-1]; own=-1 if s=='L' else 1
        kinds={'phone':((.085,0,-.028),(.145,.072,.009),(.12,.12,.15)),'cup':((.085,.0,-.045),(.075,.10,.075),(.93,.90,.84)),'book':((.10,0,-.03),(.15,.21,.015),(.30,.42,.60)),'pen':((.10,.03,-.03),(.012,.14,.012),(.15,.2,.5)),'can':((.074,0,-.042),(.058,.115,.058),(.75,.22,.20)),'coin':((.155,0,-.022),(.024,.024,.004),(.85,.70,.30)),'shoes':((.10,0,-.09),(.09,.22,.10),(.16,.13,.14)),'bottle':((.074,.02,-.042),(.055,.20,.055),(.55,.75,.85)),'bag':((.09,-.0,-.26),(.10,.34,.30),(.25,.22,.30)),'letter':((.12,0,-.02),(.13,.09,.003),(.95,.92,.86))}
        if h[1] not in kinds: raise SystemExit(f'RECIPE HOLDS knows {sorted(kinds)}')
        at,size,col=kinds[h[1]]; bpy.ops.mesh.primitive_cylinder_add(radius=.5,depth=1,vertices=20,rotation=(math.pi/2,0,0)) if h[1] in('can','cup','bottle') else bpy.ops.mesh.primitive_cube_add(size=1); bpy.ops.object.transform_apply(location=False,rotation=True,scale=False); o=bpy.context.object; paint(o,col); bone=who.rest[s+'_Hand']; rel=Matrix.Translation(bone.translation+V((at[0]*own,at[1],at[2]))*who.s)@Matrix.Diagonal((*size,1)); o.parent=who.rig; o.parent_type='BONE'; o.parent_bone='J_Bip_'+s+'_Hand'
        b=who.rig.data.bones[o.parent_bone]; o.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted(); o.matrix_basis=rel
        for t,hide in ((0,h[2]>0),(h[2],False),(h[3],True)):
            if t<1e8: o.hide_render=hide; o.keyframe_insert('hide_render',frame=round(t*FPS))
def paint(o,c):
    m=bpy.data.materials.new('p'); m.use_nodes=True; m.node_tree.nodes.clear(); i=bpy.data.images.new('p',4,4); i.pixels[:]=[*c,1]*16; q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=i; m.node_tree.nodes.active=q; o.data.materials.append(m)
def stage(w,h):
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_cavity=False; sh.show_object_outline=True; sh.object_outline_color=(.15,.08,.12); sh.show_shadows=False; sc.world=bpy.data.worlds.new('w'); sc.world.color=(.36,.44,.55)
    sh.background_type='VIEWPORT'; sh.background_color=(.62,.68,.75); sc.display.render_aa='5'; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.fps=FPS; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=88
    bpy.ops.mesh.primitive_plane_add(size=24); g=bpy.context.object; i=bpy.data.images.new('tiles',64,64); px=[]
    for y in range(64):
        for x in range(64): px+=[*((.70,.67,.61) if (x<32)==(y<32) else (.62,.59,.54)),1]
    i.pixels[:]=px; m=bpy.data.materials.new('floor'); m.use_nodes=True; m.node_tree.nodes.clear(); q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=i; q.interpolation='Closest'; m.node_tree.nodes.active=q; g.data.materials.append(m)
    for l in g.data.uv_layers[0].data: l.uv=l.uv*24
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=50; return cam
VIEWS={'front':((1.15,2.75,1.35),(0,.08,.84)),'side':((-2.95,.25,1.30),(0,.05,.84)),'back':((-1.1,-2.7,1.4),(0,0,.84))}
def look(cam,e,l): cam.location=e; cam.rotation_euler=(l-e).to_track_quat('-Z','Y').to_euler()
def follow(frames):
    """The camera goes along with a walk and stands still for everything else."""
    p=[sum(((x[0]+turn(0,x[1])@x[2]) for x in r),V((0,0,0)))/len(r) for r in frames]; lo=V((min(q.x for q in p),min(q.y for q in p),0)); hi=V((max(q.x for q in p),max(q.y for q in p),0)); mid=(lo+hi)/2
    if (hi-lo).length<.7: return [mid]*len(p)
    return [V((sum(q.x for q in w)/len(w),sum(q.y for q in w)/len(w),0)) for k in range(len(p)) for w in [p[max(0,k-12):k+13]]]

if MODE=='bake':
    m=recipe(A1[0]); work=A1[1]; body.STYLE.update(body.style(getattr(m,'STYLE',None))); clip,acts=clip_of(m); body.clear(); cast=getattr(m,'CAST','f'); ds=[Doll(k) for k in cast]; data=body.bake(clip,ds[0],ds[1] if len(ds)>1 else None); p=os.path.join(work,m.NAME+'.clip'); export(clip,data,p)
    out,curves,note,worst=measure(m,clip,data,ds,acts); frames,_=load(p); place(ds,frames); meshes(m,data,ds,note,worst,acts)
    json.dump(dict(worst={k:v for k,v in worst.items()},asked=clip.get('asked',[]),long=clip.get('long',0),twins=out['twins'],where=out['where'],curves=curves,style=body.STYLE if body.STYLE!=body.PRESETS['natural'] else None,frames=len(data)),open(os.path.join(work,'measure.json'),'w'))
    for d in ds: bpy.ops.object.select_all(action='DESELECT'); d.rig.select_set(True); bpy.context.view_layer.objects.active=d.rig; bpy.context.scene.frame_end=len(data)-1; bpy.context.scene.render.fps=FPS; bpy.ops.export_scene.fbx(filepath=os.path.join(work,'out',m.NAME+('' if d is ds[0] else '_other')+'.fbx'),use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0)
elif MODE=='film':
    p,r,out,view=A1[:4]; m=recipe(r) if r!='-' else None; body.clear(); frames,_=load(p); cast=(getattr(m,'CAST','f') if m else 'ff')[:len(frames[0])]; ds=[Doll(k) for k in cast]; place(ds,frames); os.makedirs(out,exist_ok=True); sc=bpy.context.scene
    if view=='close':
        cam=stage(560,560); furnish(m,ds,view); sc.render.film_transparent=False
        for i,(t,what) in enumerate(getattr(m,'CLOSE',[])[:5]):
            f=min(len(frames)-1,round(t*FPS)); sc.frame_set(f); d=ds[1] if what[0]=='B' and len(ds)>1 else ds[0]; ds_=d; d.show(frames[f][ds.index(d)],f); w=what[-1] if what[-1] in 'LR' else 'head'; g=d.G; c=d.P['C_Head']+V((0,0,.06)) if w=='head' else d.P[w+'_Hand']; own=-1 if w=='L' else 1; e=c+g@(V((.35,1.0,.05)) if w=='head' else V((own*.55,.75,.28))); look(cam,e,c); sc.render.filepath=os.path.join(out,f'close{i}.jpg'); bpy.ops.render.render(write_still=True)
    else:
        cam=stage(420,560); furnish(m,ds,view); e,l=(V(q) for q in (VIEWS[view] if view!='front' or len(ds)==1 else ((2.75,1.15,1.35),(0,.03,.84)))); mid=follow(frames); tall=max(d.at['C_Head'].z for d in ds)-1.39; g=turn(0,frames[0][0][1]) if len(ds)==1 else Matrix.Identity(3)
        ys=[r[0][1] for r in frames]; far=len(ds)==1 and abs((ys[-1]-ys[0]+180)%360-180)>100; T=[float(far and abs((y-ys[-1]+180)%360-180)<65) for y in ys]; T=[sum(T[min(len(T)-1,max(0,k+q))] for q in range(-15,16))/31 for k in range(len(T))]; cams=[turn(0,ys[0]+(ys[-1]-ys[0])*u*u*(3-2*u)) for u in T]   # who turns round: the camera walks round in a second, it never cuts
        want=range(len(frames)) if len(A1)<5 else [int(x) for x in A1[4].split(',')]
        for f in want: sc.frame_set(f); look(cam,mid[f]+cams[f]@e+V((0,0,tall*.8)),mid[f]+cams[f]@l+V((0,0,tall*.5))); sc.render.filepath=os.path.join(out,f'{view}_{f:04d}.jpg'); bpy.ops.render.render(write_still=True)
