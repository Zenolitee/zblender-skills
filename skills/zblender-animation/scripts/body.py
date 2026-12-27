"""The figure: key tables in, a posed skeleton out for every frame. Recipes do not touch this file.
Forward is +Y, right +X, up +Z. Angles: pitch forward, yaw right, roll right. Lengths are for a figure whose hips are at .91 m."""
import bpy, os, math, json
from mathutils import Matrix, Vector, Quaternion
DOLLS=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'dolls')
FPS=30
V=Vector
# For trunk, head and shoulders (and the face's timing). Hands, hips and feet keep the recipe's places and times, so contacts stay true.
# size: how far they go. smooth: how much their moves are rounded off. snap: above 1 a move waits, then goes faster.
PRESETS={'natural':dict(size=1,smooth=1,snap=1),'calm':dict(size=.7,smooth=1.8,snap=1),'cartoon':dict(size=1.35,smooth=.8,snap=1.25),'snappy':dict(size=1.15,smooth=.7,snap=1.3)}
STYLE=dict(PRESETS['natural'])
def style(own=None):
    """.work/style.json of the project, then the recipe's STYLE (a preset name, or a dict of preset and knobs)."""
    s={}; p=os.path.join('.work','style.json')
    if os.path.exists(p):
        with open(p,encoding='utf-8-sig') as f: s=json.load(f)
    if isinstance(own,str): s={'preset':own}
    elif own: s={**s,**own}
    name=s.pop('preset','natural')
    if name not in PRESETS or set(s)-set(STYLE): raise SystemExit(f'RECIPE style: preset is one of {list(PRESETS)}, knobs are {list(STYLE)}')
    return {**PRESETS[name],**s}
def turn(p=0,y=0,r=0):
    a=math.radians
    return Matrix.Rotation(-a(y),3,'Z')@Matrix.Rotation(-a(p),3,'X')@Matrix.Rotation(a(r),3,'Y')
def basis(a,b):
    a=a.normalized(); c=a.cross(b).normalized(); return Matrix((a,c.cross(a),c)).transposed()
def curve(ts,vs,t,snap=1):
    n=len(ts)
    if n==1 or t<=ts[0]: return list(vs[0])
    if t>=ts[-1]: return list(vs[-1])
    i=max(k for k in range(n) if ts[k]<=t)
    def slope(k,c):
        if k==0 or k==n-1: return 0
        d0=(vs[k][c]-vs[k-1][c])/(ts[k]-ts[k-1]); d1=(vs[k+1][c]-vs[k][c])/(ts[k+1]-ts[k])
        if d0*d1<=0: return 0
        w0=2*(ts[k+1]-ts[k])+ts[k]-ts[k-1]; w1=ts[k+1]-ts[k]+2*(ts[k]-ts[k-1])
        return (w0+w1)/(w0/d0+w1/d1)
    h=ts[i+1]-ts[i]; u=(t-ts[i])/h; out=[]
    if snap!=1: u=u**snap/(u**snap+(1-u)**snap)
    for c in range(len(vs[0])):
        a,b=vs[i][c],vs[i+1][c]
        out.append((2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*slope(i,c)+(-2*u**3+3*u*u)*b+(u**3-u*u)*h*slope(i+1,c))
    return out
def eased(ts,vs,t,st=PRESETS['natural']):
    """The same curve a little rounded, so that a move with several keys does not start and stop at each of them."""
    s=[curve(ts,vs,t+d*st['smooth'],st['snap']) for d in (-.067,-.033,0,.033,.067)]; return [sum(w*x[i] for w,x in zip((.1,.24,.32,.24,.1),s)) for i in range(len(s[0]))]
def ch(c,name,t,default,lag=0):
    k=c.get(name)
    return list(default) if not k else eased([x[0] for x in k],[x[1:] for x in k],t-lag,STYLE if name in('torso','head','sho','face') else PRESETS['natural'])

FING=['Thumb','Index','Middle','Ring','Little']
BODY=['C_Hips','C_Spine','C_Chest','C_UpperChest','C_Neck','C_Head']+[s+b for s in ('L_','R_') for b in ('Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','ToeBase')]
ALL=BODY+[s+f+str(i) for s in ('L_','R_') for f in FING for i in (1,2,3)]

class Doll:
    def __init__(self,kind):
        with bpy.data.libraries.load(os.path.join(DOLLS,kind+'.blend')) as (a,b): b.objects=list(a.objects)
        new=[o for o in b.objects if o and o.type in('MESH','ARMATURE')]
        for o in new: bpy.context.scene.collection.objects.link(o)
        self.rig=[o for o in new if o.type=='ARMATURE'][0]; self.kind=kind
        self.face=[o for o in new if o.type=='MESH' and o.name.startswith('Face')][0]
        self.meshes=[o for o in new if o.type=='MESH']
        self.rest={n:self.rig.data.bones['J_Bip_'+n].matrix_local.copy() for n in ALL}
        self.par={n:self.rig.data.bones['J_Bip_'+n].parent.name.replace('J_Bip_','') for n in ALL}
        self.at={n:self.rest[n].translation.copy() for n in ALL}
        self.s=self.at['C_Hips'].z/.91
        me=self.face.data; mi=[i for i,m in enumerate(me.materials) if 'FaceMouth' in m.name][0]; vs={v for f in me.polygons if f.material_index==mi for v in f.vertices}; co=[self.face.matrix_world@me.vertices[v].co for v in vs]
        z=sum(v.z for v in co)/len(co); lip=max(co,key=lambda v:v.y-abs(v.x)); self.lip=V((0,lip.y,lip.z))-self.at['C_Head']
        for b in self.rig.pose.bones: b.rotation_mode='QUATERNION'
    # ---- pose for one moment ----
    def trunk(self,c,t):
        s=self.s; P={}; R={}
        x,y,yaw=ch(c,'root',t,(0,0,0)); self.G=turn(0,yaw); self.O=V((x,y,0))
        br=c.get('breath',3.2); ph=c.get('phase',0); b=math.sin(2*math.pi*(t/br+ph)); dr=c.get('drift',0); w0=2*math.pi/c.get('period',6.4); dn=lambda k,q:dr*(math.sin(w0*k*t+q)*.6+math.sin(w0*(k+1)*t+q*2.3)*.4)
        hp=ch(c,'hip',t,(0,0,0,0,0,0)); sw=c.get('sway')
        if sw:
            k=ch(c,'swayon',t,(1,))[0]; w=math.sin(2*math.pi*(t/sw[0]+(sw[3] if len(sw)>3 else 0))); hp[0]+=sw[1]*w*k; hp[5]+=sw[2]*w*k
        R['C_Hips']=self.G@turn(*hp[3:]); P['C_Hips']=self.O+V((0,0,self.at['C_Hips'].z))+self.G@(V(hp[:3])*s)
        k=STYLE['size']; tr=[a*k for a in ch(c,'torso',t,(0,0,0),.03)]; hd=[a*k for a in ch(c,'head',t,(0,0,0),.08)]
        tr[0]+=dn(1,.4)*.5; tr[1]+=dn(1,2.1)*.7; tr[2]+=dn(1,4.0)*.5; hd[0]+=dn(2,1.0)*.7; hd[1]+=dn(1,3.2)*1.1; hd[2]+=dn(2,5.1)*.6
        if sw: tr[2]-=sw[2]*1.3*w*k; hd[2]-=sw[2]*.6*w*k
        def kid(n,rot):
            p=self.par[n]; R[n]=R[p]@rot; P[n]=P[p]+R[p]@(self.at[n]-self.at[p])
        kid('C_Spine',turn(tr[0]*.36,tr[1]*.3,tr[2]*.36)); kid('C_Chest',turn(tr[0]*.34,tr[1]*.35,tr[2]*.34)); kid('C_UpperChest',turn(tr[0]*.30-.9*b,tr[1]*.35,tr[2]*.30))
        kid('C_Neck',turn(hd[0]*.42+.4*b,hd[1]*.4,hd[2]*.42)); kid('C_Head',turn(hd[0]*.58,hd[1]*.6,hd[2]*.58))
        sh=[a*STYLE['size'] for a in ch(c,'sho',t,(0,0,0,0))]
        for i,side in enumerate('LR'):
            own=-1 if side=='L' else 1
            kid(side+'_Shoulder',Matrix.Rotation(math.radians(-own*(sh[i]+.8*b)),3,'Y')@Matrix.Rotation(math.radians(own*sh[2+i]),3,'Z'))
        self.P,self.R=P,R
    def frame(self,name,you):
        who=you if name[0]=='Y' else self; n=name[1:] if name[0]=='Y' else name
        if n=='me': return who.O,who.G,who.s
        if n=='floor': return V((0,0,0)),Matrix.Identity(3),1
        b={'hips':'C_Hips','spine':'C_Spine','chest':'C_UpperChest','head':'C_Head','L':'L_Hand','R':'R_Hand','la':'L_LowerArm','ra':'R_LowerArm','ls':'L_UpperArm','rs':'R_UpperArm'}[n]
        return who.P[b],who.R[b],who.s
    def limb(self,a,b,e,to,pole,restdir,resthinge):
        la=(self.at[b]-self.at[a]).length; lb=(self.at[e]-self.at[b]).length
        o=self.P[a]; way=to-o; d=min(max(way.length,abs(la-lb)+.002),(la+lb)*.996); way.normalize()
        k=(la*la-lb*lb+d*d)/(2*d); pp=(pole-way*pole.dot(way)).normalized()
        j=way*k+pp*math.sqrt(max(0,la*la-k*k)); h=pp.cross(way)
        r0a=basis(self.at[b]-self.at[a],resthinge); r0b=basis(self.at[e]-self.at[b],resthinge)
        self.R[a]=basis(j,h)@r0a.inverted(); self.R[b]=basis(way*d-j,h)@r0b.inverted()
        self.P[b]=o+j; self.P[e]=o+way*d; self.ext=d/(la+lb)
    # ---- arms, the way arms work ----
    def want(self,c,t,you,side):
        """Where the palm should be, which way the hand points and which way the elbow, at one moment."""
        own=-1 if side=='L' else 1; keys=c['_'+side]; pts=[];last=None
        for k in keys:
            O,B,q=self.frame(k[1],you); pole=k[6] if len(k)>6 and k[6] else (own*.8,-.55,-.55)
            r=(basis(B@V(k[3]),B@V(k[4]))@basis(V((own,0,0)),V((0,0,-1))).inverted()).to_quaternion()
            if last and last.dot(r)<0: r.negate()
            last=r; pts.append(list(O+B@(V(k[2])*q))+list(r)+[k[5]]+list(self.G@V(pole)))
        v=eased([k[0] for k in keys],pts,t); r=Quaternion(v[3:7]); r.normalize()
        # how far out the hand should be on its way: a hand swings round the shoulder, it does not cut past the chest
        ts=[k[0] for k in keys]; i=max([n for n in range(len(ts)) if ts[n]<=t] or [0]); j=min(i+1,len(ts)-1); self.out=0
        if i!=j and keys[i][1][0]!='Y' and keys[j][1][0]!='Y':
            u=(t-ts[i])/(ts[j]-ts[i]); u=u*u*(3-2*u); o=self.P[side+'_UpperArm']; a,b=((V(pts[n][:3])-o).length for n in (i,j)); self.out=max(0,a+(b-a)*u-(V(v[:3])-o).length)*.85
        return V(v[:3]),r.to_matrix(),v[7],V(v[8:11])
    def reach(self,side,wrist,pole,phi):
        """Shoulder, elbow and hinge with the elbow swung round by phi degrees."""
        U,E,H=(side+x for x in ('_UpperArm','_LowerArm','_Hand')); la=(self.at[E]-self.at[U]).length; lb=(self.at[H]-self.at[E]).length
        o=self.P[U]; way=wrist-o; near=math.sqrt(la*la+lb*lb-2*la*lb*math.cos(math.radians(27))); d=min(max(way.length,near),(la+lb)*.99); way.normalize()
        k=(la*la-lb*lb+d*d)/(2*d); pp=(pole-way*pole.dot(way)).normalized(); pp=Matrix.Rotation(math.radians(phi),3,way)@pp
        j=way*k+pp*math.sqrt(max(0,la*la-k*k)); return o,o+j,o+way*d,pp.cross(way),d/(la+lb)
    @staticmethod
    def wrist_of(own,fore,h,R):
        """Bend to the palm, bend to the thumb, twist: from a handshake, in degrees."""
        f=R@V((own,0,0)); p=R@V((0,0,-1)); n=(-own*h); n=(n-fore*n.dot(fore)).normalized(); p0=f.rotation_difference(fore)@p; p0=(p0-fore*p0.dot(fore)).normalized(); t0=own*fore.cross(p0)
        tw=math.degrees(math.atan2(n.cross(p0).dot(fore),n.dot(p0)))*own; a=math.degrees(fore.angle(f,0)); x,y=f.dot(p0),f.dot(t0); m=math.hypot(x,y)
        return (a*x/m,a*y/m,tw) if m>1e-6 else (0,0,tw)
    @staticmethod
    def hand_of(own,fore,h,b,s,tw):
        n=(-own*h); n=(n-fore*n.dot(fore)).normalized(); p0=Matrix.Rotation(math.radians(tw*own),3,fore)@n; t0=own*fore.cross(p0); a=math.hypot(b,s)
        if a>1e-6: d=(p0*b+t0*s)/a; f=fore*math.cos(math.radians(a))+d*math.sin(math.radians(a)); p=fore.rotation_difference(f)@p0
        else: f,p=fore,p0
        return basis(f,p)@basis(V((own,0,0)),V((0,0,-1))).inverted(),f,p
    def crowd(self,pt,who):
        """How far a point is inside somebody's trunk, 0 when it is clear."""
        lo,hi=who.P['C_Hips'],who.P['C_UpperChest']+who.R['C_UpperChest']@V((0,0,.12*who.s)); ax=hi-lo; u=(pt-lo).dot(ax)/ax.length_squared
        if u<-.05 or u>1: return 0
        q=who.R['C_UpperChest' if u>.6 else 'C_Spine' if u>.25 else 'C_Hips'].inverted()@(pt-lo-ax*u); r=math.hypot(q.x/(.155*who.s),(q.y-.01)/(.115*who.s)); return max(0,1-r)
    def plan(self,c,states,me,other):
        """Every frame of both arms: the elbow goes wherever the wrist stays comfortable, nothing bends further than it can, and nothing jumps."""
        n=len(states); s=self.s; GR=list(range(-110,111,10)); self.odd=[]
        for side in 'LR':
            own=-1 if side=='L' else 1; keys=c.get(side) or [(0,'rest')]
            c['_'+side]=[(k[0],'me',(own*.215,.02,.80),(own*.06,.16,-1),(-own*1,.12,0),.32,(own*.35,-1,-.1)) if k[1]=='rest' else k for k in keys]
            W=[];cost=[];swing=[]
            for f in range(n):
                states[f].use(); self.P[side+'_UpperArm']=self.P[side+'_Shoulder']+self.R[side+'_Shoulder']@(self.at[side+'_UpperArm']-self.at[side+'_Shoulder']); self.want(c,f/FPS,other,side); swing.append(self.out)
            swing=soft(swing,2)
            for f in range(n):
                states[f].use(); d=self; you=other
                d.P[side+'_UpperArm']=d.P[side+'_Shoulder']+d.R[side+'_Shoulder']@(d.at[side+'_UpperArm']-d.at[side+'_Shoulder'])
                pos,R,curl,pole=d.want(c,f/FPS,you,side); way=pos-d.P[side+'_UpperArm']; pos=pos+way.normalized()*swing[f]
                # the shoulder blade goes along when the arm goes up
                way=pos-d.P[side+'_UpperArm']; up=max(0,min(1,(way.normalized().z+.05)/.85)); up=up*up*(3-2*up)*13
                if up>.01:
                    d.R[side+'_Shoulder']=Matrix.Rotation(math.radians(-own*up),3,d.G@V((0,1,0)))@d.R[side+'_Shoulder']; d.P[side+'_UpperArm']=d.P[side+'_Shoulder']+d.R[side+'_Shoulder']@(d.at[side+'_UpperArm']-d.at[side+'_Shoulder'])
                W.append((pos,R,curl,pole)); wr=pos-R@V((own,0,0))*(.075*s)-R@V((0,0,-1))*(.018*s); row=[]
                for g in GR:
                    o,E,H,h,_=d.reach(side,wr,pole,g); fore=(H-E).normalized(); b,v,tw=d.wrist_of(own,fore,h,R); over=lambda x,l,k:(max(0,abs(x)-l)/k)**2
                    q=over(b,45,14)+over(v,15,9)+over(tw,55,16)+.3*(g/40)**2+(max(0,E.z-o.z+.03-max(0,H.z-o.z-.16))/.035)**2
                    if you or True:
                        for w in ([d,you] if you else [d]):
                            for x in (E,E.lerp(H,.5)): q+=(d.crowd(x,w)/.1)**2
                    row.append(min(q,400))
                cost.append(row)
            if c.get('seam'):   # a loop: the elbow is at the same place at both ends
                a,b=(min(n-1,round(x*FPS)) for x in c['seam']); i=min(range(len(GR)),key=lambda k:cost[a][k]+cost[b][k])
                for f in [*range(a,min(n,a+5)),*range(max(0,b-4),b+1)]: cost[f]=[q+(0 if k==i else 4000) for k,q in enumerate(cost[f])]
            # the smoothest way through the frames
            m=len(GR); best=[cost[0]]; back=[]
            for f in range(1,n):
                r=[];bk=[]
                for i in range(m):
                    k=min(range(max(0,i-3),min(m,i+4)),key=lambda k:best[-1][k]+1.6*(i-k)**2); r.append(best[-1][k]+1.6*(i-k)**2+cost[f][i]); bk.append(k)
                best.append(r); back.append(bk)
            i=min(range(m),key=lambda k:best[-1][k]); path=[i]
            for bk in back[::-1]: i=bk[i]; path.append(i)
            phi=soft([GR[i] for i in path[::-1]],3)
            # what the wrist is asked for, unwound, then held to what it can do
            ask=[];last=None
            for f in range(n):
                states[f].use(); pos,R,curl,pole=W[f]; wr=pos-R@V((own,0,0))*(.075*s)-R@V((0,0,-1))*(.018*s); o,E,H,h,_=self.reach(side,wr,pole,phi[f]); b,v,tw=self.wrist_of(own,(H-E).normalized(),h,R)
                if last is not None and abs(tw)>100 and last*tw<0: tw-=math.copysign(360,tw) # past the end of its turn: stay on the side it came from
                last=tw; ask.append((b,v,tw))
            lim=lambda x,l: x if abs(x)<l*.7 else math.copysign(l*.7+l*.3*math.tanh((abs(x)-l*.7)/(l*.3)),x)
            got=[(lim(b,60),lim(v,24),lim(tw,78)) for b,v,tw in ask]
            for f in range(n):
                k=max(abs(a-b)-j for a,b,j in zip(ask[f],got[f],(8,8,8)))
                if k>12: self.odd.append((side,f/FPS,[round(x) for x in ask[f]]))
            got=list(zip(*[soft(list(x),1.6) for x in zip(*got)]))
            for f in range(n):
                states[f].use(); pos,R,curl,pole=W[f]; b,v,tw=got[f]; Rh=R
                for _ in range(4): # the palm stays where it was asked for
                    wr=pos-Rh@V((own,0,0))*(.075*s)-Rh@V((0,0,-1))*(.018*s); o,E,H,h,ext=self.reach(side,wr,pole,phi[f]); fore=(H-E).normalized(); Rh,_,_=self.hand_of(own,fore,h,b,v,tw)
                U,L,HN=side+'_UpperArm',side+'_LowerArm',side+'_Hand'; hinge=V((0,0,own)); self.ext=ext
                self.R[U]=basis(E-o,h)@basis(self.at[L]-self.at[U],hinge).inverted(); self.R[L]=basis(H-E,h)@basis(self.at[HN]-self.at[L],hinge).inverted(); self.P[L]=E; self.P[HN]=H; self.R[HN]=Rh
                self.R[L]=Matrix.Rotation(math.radians(tw*own*.55),3,fore)@self.R[L]
                t=f/FPS; keys=c['_'+side]; ts=[k[0] for k in keys]
                i=max([k for k in range(len(ts)) if ts[k]<=t] or [0]); j=min(i+1,len(ts)-1); u=0 if i==j else min(1,max(0,(t-ts[i])/(ts[j]-ts[i]))); u=u*u*(3-2*u)
                a,b_=keys[i][1],keys[j][1]; name=a if a==b_ else (b_ if u>=.5 else a); w=(1 if a==b_ else abs(u-.5)*2) if name[0]=='Y' or name=='head' else 0
                self.anchor[side]=(name,w); self.fingers(c,t,side,own,curl)
    def fingers(self,c,t,side,own,curl):
        for fi,fn in enumerate(FING):
            for q in (1,2,3):
                n=side+'_'+fn+str(q)
                par=self.par[n]
                ang=curl*(.75 if q==1 else 1.0 if q==2 else .7)*(1+.08*(fi-2))*math.radians(80)
                ov=c.get('fingers'+side)
                if ov: 
                    o=curve([k[0] for k in ov],[k[1:] for k in ov],t); ang=o[fi]*math.radians(85)*(.8 if q==1 else 1)
                if fn=='Thumb':
                    fold=ch(c,'fold'+side,t,(0,))[0] # 1: over the closed fingers
                    z=math.radians(16 if q==1 else 4)+ang*.2; y=ang*.3+(math.radians(14) if q==1 else 0); z+=(math.radians(30+10*q)-z)*fold; y+=(math.radians(20)-y)*fold
                    rot=Matrix.Rotation(-own*z,3,'Z')@Matrix.Rotation(own*y,3,'Y')
                else: rot=Matrix.Rotation(own*ang,3,'Y')
                self.R[n]=self.R[par]@rot; self.P[n]=self.P[par]+self.R[par]@(self.at[n]-self.at[par])
    def legs(self,c,t):
        s=self.s
        for side in 'LR':
            own=-1 if side=='L' else 1; A=side+'_'
            self.R[A+'UpperLeg']=self.R['C_Hips']; self.P[A+'UpperLeg']=self.P['C_Hips']+self.R['C_Hips']@(self.at[A+'UpperLeg']-self.at['C_Hips'])
            keys=c.get('F'+side) or [(0,.075*own,0,0,6*own,0)]
            pts=[]
            for k in keys:
                if c.get('F'+side): pts.append(list(k[1:])); continue
                x,y,yaw=ch(c,'root',k[0],(0,0,0)); G=turn(0,yaw); o=V((x,y,0))+G@(V((k[1],k[2],k[3]))*s); pts.append([o.x,o.y,o.z,yaw+k[4],k[5]])
            v=curve([k[0] for k in keys],pts,t); G=turn(0,v[3]); heel=v[4]
            ball=V((0,.11*s,0)); up=self.at[A+'Foot'].z; full=((self.at[A+'LowerLeg']-self.at[A+'UpperLeg']).length+(self.at[A+'Foot']-self.at[A+'LowerLeg']).length)*.992
            for _ in range(25):
                rot=G@turn(heel); ank=V(v[:3])+G@ball+rot@(V((0,0,up))-ball)
                if heel<0: ank.z+=.165*s*math.sin(math.radians(-heel)) # toes up: it rolls on the heel
                if (ank-self.P[A+'UpperLeg']).length<full or heel>44: break
                heel+=1.5
            self.limb(A+'UpperLeg',A+'LowerLeg',A+'Foot',ank,(self.R['C_Hips'] if c.get('lie') else G)@V((own*.05,1,0)),None,V((-1,0,0)))
            self.R[A+'Foot']=rot; n=A+'ToeBase'; self.P[n]=self.P[A+'Foot']+rot@(self.at[n]-self.at[A+'Foot']); self.R[n]=G@turn(heel*.12 if heel>0 else heel) if v[2]<.02 else rot
            if self.ext>.994 and c.get('warn',1): self.long=getattr(self,'long',0)+1
    def look(self,c,t):
        e=ch(c,'face',t,(0,0,0)); per=c.get('period',2.7); per/=max(1,round(per/2.7)) # a blink now and then while the eyes are open
        bl=max(0,1-abs(((t+c.get('phase',0)*3)%per)-.4)/.08); e[0]=max(e[0],bl if e[0]<.3 else 0); self.eyes=e
    def show(self,x,f):
        """Key one frame of the exported file on the doll."""
        I=Matrix.Identity(3); O,yaw,hip,feet,q,face=x; G=turn(0,yaw); R={}; P={}
        for n in ALL:
            R[n]=G@q[n].to_matrix(); p=self.par[n]; P[n]=O+G@hip if n=='C_Hips' else P[p]+R[p]@(self.at[n]-self.at[p])
        self.P,self.R,self.G,self.O=P,R,G,O
        for n in ALL:
            pb=self.rig.pose.bones['J_Bip_'+n]; r=self.rest[n].to_3x3(); p=self.par[n]
            z=(r.inverted()@(R[p] if p in R else I).inverted()@R[n]@r).to_quaternion()
            if pb.rotation_quaternion.dot(z)<0: z.negate()
            pb.rotation_quaternion=z; pb.keyframe_insert('rotation_quaternion',frame=f)
            if n=='C_Hips': pb.location=r.inverted()@(P[n]-self.at[n]); pb.keyframe_insert('location',frame=f)
        for s_ in 'LR': # the skirt goes along with the thighs, as cloth would
            for part,k in (('Front',1.0),('Side',.9),('Back',.25)):
                pb=self.rig.pose.bones.get(f'J_Sec_{s_}_Skirt{part}')
                if not pb: continue
                z=(R['C_Hips'].inverted()@R[s_+'_UpperLeg']).to_quaternion(); z=Quaternion().slerp(z,k); r=self.rig.data.bones[pb.name].matrix_local.to_3x3(); pb.rotation_quaternion=(r.inverted()@z.to_matrix()@r).to_quaternion(); pb.keyframe_insert('rotation_quaternion',frame=f)
        k=self.face.data.shape_keys.key_blocks
        for n,w in zip(('shut','smile','oh'),face): k[n].value=min(1,max(0,w)); k[n].keyframe_insert('value',frame=f)
class Moment:
    """One person in one frame, to come back to."""
    def __init__(self,ds):
        for d in ds: d.anchor={}
        self.kept=[(d,dict(P=d.P,R=d.R,G=d.G,O=d.O,anchor=d.anchor)) for d in ds]
    def use(self):
        for d,k in self.kept: d.__dict__.update(k)
def soft(x,sig):
    """A gentle running average that keeps the ends."""
    r=int(sig*3); w=[math.exp(-.5*(k/sig)**2) for k in range(-r,r+1)]; n=len(x); return [sum(w[k+r]*x[min(n-1,max(0,i+k))] for k in range(-r,r+1))/sum(w) for i in range(n)]
def solve(clip,A,B):
    """Trunks first, then the arms of each over the whole clip. The one who is held comes first."""
    ds=[(A,clip['A'])]+([(B,clip['B'])] if B else []); out=[]
    for f in range(round(clip['len']*FPS)+1):
        for d,c in ds: d.trunk(c,f/FPS)
        if B: together(A,B,clip,f/FPS)
        out.append(Moment([d for d,_ in ds]))
    for d,c in (ds[::-1] if clip.get('order')=='BA' else ds):
        d.plan(c,out,d,B if d is A else A)
        seen={}
        for side,t,q in d.odd: seen.setdefault((side,round(t*2)/2),(t,q))
        if seen: clip.setdefault('asked',[]).extend(f"{('A ' if d is A else 'B ') if B else ''}{'left' if k[0]=='L' else 'right'} wrist at {t:.2f} s: bend {q[0]}, sideways {q[1]}, twist {q[2]}" for k,(t,q) in seen.items())
    return out
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def together(A,B,clip,t):
    """Faces level, and lips that meet, whatever the two heights. Do the same in the engine if your characters differ in height."""
    m=max(ch(clip[k],'meet',t,(0,))[0] for k in 'AB'); l=max(m,max(ch(clip[k],'level',t,(0,))[0] for k in 'AB'))
    if l<=0: return
    a=A.P['C_Head']+A.R['C_Head']@A.lip; b=B.P['C_Head']+B.R['C_Head']@(V(clip['spot']) if 'spot' in clip else B.lip); g=A.G.inverted()@(b-a)
    lift=lambda d,v:[d.P.__setitem__(n,d.P[n]+v) for n in list(d.P)]
    hi,lo=(B,A) if g.z>0 else (A,B); z=abs(g.z)*l; up=min(z*.45,.05); lift(lo,V((0,0,up))); lift(hi,V((0,0,-min(z-up,.13))))
    side=max(-.12,min(.12,g.x))*m/2; ahead=max(-.16,min(.16,g.y-clip.get('press',.004)))*m/2; v=A.G@V((side,ahead,0)); k=clip.get('lead',.5)*2; lift(A,v*k); lift(B,-v*(2-k))
def bake(clip,A,B):
    n=round(clip['len']*FPS)+1; data=[]; frames=solve(clip,A,B)
    ds=[(A,clip['A'])]+([(B,clip['B'])] if B else [])
    for f in range(n):
        t=f/FPS
        frames[f].use()
        for d,c in ds: d.legs(c,t); d.look(c,t)
        data.append([snap(d,c,t,B if d is A else A) for d,c in ds])
    for d,_ in ds:
        clip['long']=getattr(d,'long',0); d.long=0
    return data
def snap(d,c,t,you):
    fr=[]
    for side in 'LR':
        name,w=d.anchor[side]
        O,B,q=d.frame(name,you); wr=d.P[side+'_Hand']
        fr.append((name,w,B.inverted()@(wr-O)/q))
    return dict(root=(d.O.copy(),d.G.copy()),R={n:d.R[n].to_quaternion() for n in ALL},P={n:d.P[n].copy() for n in ALL},hip=d.G.inverted()@(d.P['C_Hips']-d.O),hands=fr,
        feet=[d.G.inverted()@(d.P[s+'_Foot']-d.O) for s in 'LR'],face=list(d.eyes),level=ch(c,'level',t,(0,))[0],meet=ch(c,'meet',t,(0,))[0])
