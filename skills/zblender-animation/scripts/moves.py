"""What a recipe is written with: one Act per person. Times in seconds, metres, degrees. x right, y forward, z up, 0 = floor.
pitch + = bow forward, yaw + = turn right, roll + = lean right. Whatever a call does not name stays as it was in the key before it."""
import math
from body import curve
STAND=dict(dx=.075,dy=0,dyaw=7)
def _own(s): return -1 if s=='L' else 1
# name: (follows, palm at, fingers point, palm faces, curl, elbow points) for the RIGHT hand; the left is its mirror image. Elbow None = natural.
HANDS={
 'rest':None,                                                                     # hanging beside the thigh
 'hip':('hips',(.145,.03,.05),(-.3,.6,-.7),(-.95,-.1,.1),.3,(1,-.7,.1)),           # hand on the hip, elbow out
 'front':('hips',(.033,.168,-.045),(-.35,.25,-.9),(0,-1,0),.40,(.3,-.45,-.85)),            # hands together in front of the thighs (left a little behind)
 'behind':('hips',(.03,-.15,.02),(-.8,0,-.6),(0,-1,0),.35,(1,-.5,-.2)),            # behind the back; pass 'side' on the way
 'side':('me',(.30,-.02,.95),(.1,.05,-1),(-1,0,0),.3,(.6,-1,-.1)),                 # out past the hip, on the way behind or into a pocket
 'pocket':('hips',(.150,.045,-.045),(-.10,.35,-.93),(-1,0,.05),.35,(.75,-1,.0)),   # in the trouser or jacket pocket
 'belly':('spine',(-.02,.135,.0),(-.95,.1,-.05),(0,-1,0),.25,(.9,0,-.5)),
 'chest':('chest',(-.02,.135,-.02),(-.75,-.05,.55),(0,-1,0),.25,(.9,0,-.6)),       # flat on the breastbone
 'fist':('me',(.13,.19,1.17),(-.1,.3,.9),(-.9,0,0),1.0,(.9,0,-.4)),                # a fist in front of the chest, ready to cheer
 'elbow':('chest',(-.10,.135,-.13),(-.95,-.15,.15),(0,-1,0),.45,(.9,0,-.4)),       # holding the other arm, shy
 'mouth':('head',(.016,.128,.010),(-.7,.05,.6),(0,-1,.1),.35,(.9,0,-.6)),         # hiding a laugh or a yawn
 'chin':('head',(.035,.090,-.082),(-.45,-.1,.85),(-.4,-.85,.2),.75,(.5,.3,-.9)),   # thinking
 'cheek':('head',(.088,.06,-.01),(-.05,-.2,.95),(-.95,-.25,0),.25,(.6,.4,-.9)),    # resting the face on a hand
 'ear':('head',(.105,.02,.01),(-.05,-.35,.9),(-.95,.1,0),.45,(.8,-.1,-.7)),        # phone at the ear, tucking hair
 'eyes':('head',(.045,.105,.03),(-.6,-.1,.75),(-.2,-.95,0),.55,(.8,.2,-.6)),       # rubbing an eye
 'nape':('head',(.05,-.10,-.06),(-.7,-.2,.5),(-.1,.95,.1),.35,(1,-.1,.5)),         # scratching the back of the neck
 'up':('me',(.27,.04,1.72),(.15,.1,1),(-.9,.3,0),.3,(1,-.2,.1)),                   # straight up
 'wave':('me',(.30,.14,1.42),(.12,.05,1),(-.1,1,0),.12,(.9,-.2,-.6)),              # greeting: move x by .06 to and fro
 'phone':('me',(.055,.25,1.13),(-.35,.75,.45),(-.55,-.45,.75),.5,(.8,-.1,-.8)),    # looking at a phone held low
 'read':('me',(.13,.27,1.10),(-.15,.75,.55),(-.75,-.25,.55),.4,(.8,-.2,-.8)),      # one side of an open book
 'reach':('me',(.14,.44,1.15),(-.05,1,.15),(-.2,0,-1),.12,(.6,-.2,-.9)),           # out in front, to press or take
 'offer':('me',(.10,.36,1.10),(-.1,1,.05),(0,.05,1),.18,(.6,-.2,-.9)),             # palm up
 'lap':('hips',(.085,.225,.085),(-.45,.9,-.15),(0,.1,-1),.25,(.9,-.5,-.1)),              # seated: on the thigh
 'desk':('floor',(.13,.10,.725),(-.45,.9,-.05),(0,0,-1),.2,(.9,-.2,-.2)),             # seated: flat on a desk .70 high
}
def hand(side,name,**k):
    o=_own(side); h=HANDS[name]
    if h is None: h=('me',(.215,.02,.80),(.06,.16,-1),(-1,.12,0),.32,(.35,-1,-.1))
    f,at,fi,pa,cu,el=h; m=lambda v:(v[0]*o,v[1],v[2]); at=m(at)
    if side=='L' and name in('front','belly','chest','elbow','behind'): at=(at[0],at[1]-.018 if at[1]>0 else at[1]+.018,at[2]-.012) # under the right one
    d=dict(on=f,at=at,fingers=m(fi),palm=m(pa),curl=cu,elbow=m(el)); d.update(k); return d

class Act:
    def __init__(self,x=0,y=0,yaw=0,stance=None):
        self.c={}; self.r=[(0,x,y,yaw)]; self.st=dict(STAND,**(stance or {})); self.ch={}; self.h={s:[(0,hand(s,'rest'))] for s in 'LR'}; self.f={}; self.touched={}
        self.walks=[]
        for s in 'LR': self.f[s]=[(0,)+self._stand(s,(x,y,yaw))+(0,)]
    # ---- the trunk ----
    def _key(self,name,t,vals,names,base):
        ks=self.ch.setdefault(name,[(0,)+tuple(base)]); last=max((k for k in ks if k[0]<=t),key=lambda k:k[0])
        bad=set(vals)-set(names)
        if bad: raise SystemExit(f'RECIPE {name}() has no {sorted(bad)}; it knows {list(names)}')
        new=(t,)+tuple(vals.get(n,last[i+1]) for i,n in enumerate(names)); ks[:]=sorted([k for k in ks if abs(k[0]-t)>1e-4]+[new]); return self
    def hip(self,t,**v):   return self._key('hip',t,v,('x','y','z','pitch','yaw','roll'),(0,0,-.01,0,0,0))
    def torso(self,t,**v): return self._key('torso',t,v,('pitch','yaw','roll'),(0,0,0))
    def head(self,t,**v):  return self._key('head',t,v,('pitch','yaw','roll'),(0,0,0))
    def shoulders(self,t,**v):
        """up / fwd for both, or upL upR fwdL fwdR (degrees, 0 to 25)."""
        for a in ('up','fwd'):
            if a in v: q=v.pop(a); v.setdefault(a+'L',q); v.setdefault(a+'R',q)
        return self._key('sho',t,v,('upL','upR','fwdL','fwdR'),(0,0,0,0))
    def face(self,t,**v):  return self._key('face',t,v,('shut','smile','oh'),(0,.15,0))
    def hold(self,t,*parts):
        """Everything (or only the named: hip torso head sho face L R) stays as it is until t."""
        for p in parts or list(self.ch)+['L','R']:
            if p in 'LR': ks=self.h[p]; ks.append((t,dict(ks[-1][1])))
            elif p in self.ch: ks=self.ch[p]; ks.append((t,)+ks[-1][1:]); ks.sort()
        return self
    # ---- hands ----
    def hand(self,side,t,where=None,**k):
        """where: a name from HANDS. Or change it: on= at= fingers= palm= curl= elbow= ; dx dy dz move it from there. 'LR' does both, mirrored."""
        for s in side:
            k2=dict(k); d=[k2.pop(n,0) for n in ('dx','dy','dz')]
            if len(side)==2:
                for n in ('at','fingers','palm','elbow'):
                    if n in k2 and s=='L': v=k2[n]; k2[n]=(-v[0],v[1],v[2])
                if s=='L': d[0]=-d[0]
            bad=set(k2)-{'on','at','fingers','palm','curl','elbow'}
            if bad or where and where not in HANDS: raise SystemExit(f"RECIPE hand(): unknown {sorted(bad) or where}. Places: {', '.join(HANDS)}")
            ks=self.h[s]; h=hand(s,where,**k2) if where else dict(max((q for q in ks if q[0]<=t),key=lambda q:q[0])[1],**k2)
            h['at']=tuple(a+b for a,b in zip(h['at'],d)); ks[:]=sorted([q for q in ks if abs(q[0]-t)>1e-4]+[(t,h)],key=lambda q:q[0])
        return self
    def fingers(self,side,t,thumb=.2,index=.2,middle=.2,ring=.2,little=.2,fold=0):
        """One by one: 0 straight, 1 closed. fold=1 lays the thumb over the closed fingers."""
        for s in side:
            for name,first,new in (('fingers'+s,(0,.3,.3,.33,.35,.38),(t,thumb,index,middle,ring,little)),('fold'+s,(0,0),(t,fold))):
                ks=self.c.setdefault(name,[first]); ks[:]=sorted([k for k in ks if abs(k[0]-t)>1e-4]+[new])
        return self
    # ---- where they stand ----
    def _stand(self,s,root,dx=None,dy=None,dyaw=None):
        x,y,yaw=root; dx=self.st['dx'] if dx is None else dx; dy=self.st['dy'] if dy is None else dy; dyaw=self.st['dyaw'] if dyaw is None else dyaw
        o=_own(s); a=math.radians(-yaw); X,Y=o*dx,dy; return (x+X*math.cos(a)-Y*math.sin(a),y+X*math.sin(a)+Y*math.cos(a),0,yaw+o*dyaw)
    def root(self,t,x=None,y=None,yaw=None):
        """Where the body is going; the feet do not follow by themselves: see step, walk, turn."""
        l=self.r[-1]; self.r.append((t,l[1] if x is None else x,l[2] if y is None else y,l[3] if yaw is None else yaw)); self.r.sort(); return self
    def at(self,t): return tuple(curve([k[0] for k in self.r],[k[1:] for k in self.r],t))
    def _put(self,s,*keys):
        self.f[s]=[k for k in self.f[s] if k[0]<keys[0][0]-1e-4]+list(keys)
    def step(self,side,t0,t1,to=None,dx=None,dy=None,dyaw=None,lift=.05,heel=0):
        """Pick the foot up at t0 and set it down at t1, beside where the body is at `to` (a time; default t1) or at dx, dy from there."""
        l=self.f[side][-1]; p=self._stand(side,self.at(t1 if to is None else to),dx,dy,dyaw); d=t1-t0; m=lambda k:[l[1+i]+(p[i]-l[1+i])*k for i in (0,1)]; y=lambda k:l[4]+(p[3]-l[4])*k
        self._put(side,(t0,)+l[1:],(t0+d*.16,*m(.02),lift*.6,y(.04),max(min(26,lift*520),l[5])),(t0+d*.55,*m(.62),lift,y(.65),10),(t1-d*.12,*m(1.0),.012,y(1),2),(t1,)+p+(heel,)); return self
    def stamp(self,side,t0,t1,lift=.18):
        """Knee up at t0, held a moment, hard down at t1 on the same spot. Name t1 in HITS and key hips, trunk and arms onto it."""
        l=self.f[side][-1]; q=t1-.11; u=l[1:3]; self._put(side,(t0,)+l[1:],(q-.07,*u,lift,l[4],16),(q,*u,lift+.005,l[4],10),(t1,*u,0,l[4],0)); return self
    def heel(self,side,t0,t1,deg):
        """Raise (or +0 lower) the heel on the spot; negative lifts the toes instead (tapping)."""
        for s in side: l=self.f[s][-1]; self._put(s,(t0,)+l[1:],(t1,)+l[1:5]+(deg,))
        return self
    def turn(self,t0,t1,to,lead=None):
        """Turn on the spot to yaw `to`: eyes and head first, then the shoulders, then hips and feet in small steps."""
        l=self.at(t0); a=to-l[2]; d=t1-t0; o='R' if a>0 else 'L'; i='L' if o=='R' else 'R'; n=max(1,math.ceil(abs(a)/100)); sg=1 if a>0 else -1
        h=min(50,abs(a)*.5)*sg
        self.root(t0+d*.10); self.root(t1-d*.12,yaw=to)
        self.head(t0); self.head(t0+d*.22,yaw=h,pitch=3); self.head(t0+d*.62,yaw=h*.5,pitch=1); self.head(t1+.05,yaw=0,pitch=0)
        self.torso(t0+d*.05); self.torso(t0+d*.34,yaw=h*.45,roll=2*sg); self.torso(t1-d*.05,yaw=-3*sg,roll=0); self.torso(t1+.3,yaw=0)
        self.hip(t0); self.hip(t0+d*.35,x=.02*-sg,z=-.03); self.hip(t0+d*.6,z=-.015); self.hip(t1-d*.02,x=0,z=-.028); self.hip(t1+.3,z=-.01)
        each=d*.92/(n*2)
        for s in 'LR':   # hanging hands swing out a little and come after the body
            b=self.h[s][-1][1]
            if b['at']==hand(s,'rest')['at']: w=0 if s==o else .10; self.hand(s,t0+d*.05+w); self.hand(s,t0+d*.45+w,'rest',dx=(.05 if s==i else .03)*_own(s),dy=-.055 if s==o else .06); self.hand(s,t1+.18+w*1.5,'rest')
        for k in range(n):
            q=t0+d*.12+k*2*each; self.step(o,q,q+each*.98,to=min(t1,q+each*2.0),lift=.028); self.step(i,q+each*1.02,q+each*2.0,to=min(t1,q+each*2.6),lift=.028)
        self.step(o,t1-d*.05,t1+d*.12,to=t1+1,lift=.025) if n>1 else None
        return self
    def walk(self,t0,t1,x=None,y=None,stride=.55,arms=True,first='R'):
        """Walk to (x,y) in the way they face, from standing to standing. Ends with the feet together."""
        a=self.at(t0); x=a[0] if x is None else x; y=a[1] if y is None else y; dist=math.hypot(x-a[0],y-a[1]); n=max(2,round(dist/stride)); yaw=math.degrees(math.atan2(x-a[0],y-a[1])); yaw=a[2] if abs((yaw-a[2]+180)%360-180)<12 else yaw
        d=(t1-t0)/(n+1); self.walks.append((t0,t1))
        self.root(t0); self.root(t0+d*.6,a[0]+(x-a[0])*.18/n,a[1]+(y-a[1])*.18/n,yaw); self.root(t0+d*1.0,a[0]+(x-a[0])*.5/n,a[1]+(y-a[1])*.5/n,yaw)
        for k in range(1,n): self.root(t0+d*(k+1),a[0]+(x-a[0])*(k+.60)/n,a[1]+(y-a[1])*(k+.60)/n,yaw)
        self.root(t1+d*.25,x,y,yaw)
        other={'R':'L','L':'R'}; s=first; self.torso(t0); self.torso(t0+d*.6,pitch=4)
        for k in range(n+1):
            q=t0+d*k+ (d*.15 if k==0 else 0); land=t0+d*(k+1); last=k==n
            X=a[0]+(x-a[0])*min(1,(k+1)/n); Y=a[1]+(y-a[1])*min(1,(k+1)/n); p=self._stand(s,(X,Y,yaw),dx=self.st['dx'] if last or k==n-1 else .06,dy=0,dyaw=self.st['dyaw'] if last or k==n-1 else 3)
            l=self.f[s][-1]; m=lambda u:[l[1+i]+(p[i]-l[1+i])*u for i in (0,1)]; w=lambda u:l[4]+(p[3]-l[4])*u
            if k>0: self._put(s,(q-d*.32,)+l[1:5]+(0,)) if l[0]<q-d*.32 else None
            self._put(s,(q,*m(.0),0,w(0),0 if k==0 else 30),(q+d*.10,*m(.008),.05,w(.05),40),(q+d*.26,*m(.18),.065,w(.2),36),(q+d*.60,*m(.68),.06 if not last else .04,w(.7),8),(land-d*.06,*m(1.0),.015,w(1),-13 if not last else 0),(land+d*.10,)+p+(0,))
            sg=_own(s); g=.45 if last else 1
            self.hip(q+d*.5,z=-.008,x=-.018*sg*g,roll=1.5*sg*g,yaw=0); self.hip(land,z=-.058 if not last else -.025,yaw=-6*sg*(0 if last else 1),x=0,roll=0)
            self.torso(land,yaw=6*sg*(0 if last else 1),pitch=4 if k<n-1 else 0 if last else 1)
            if arms:
                for q_ in 'LR':
                    f=1 if q_!=s else -1; f=0 if last else f
                    self.hand(q_,land+d*.04,'rest',dy=.17*f if f>0 else .13*f,dz=(.03 if f>0 else .015)*abs(f),dx=-.02*_own(q_)*abs(f),elbow=(.06*_own(q_),-1,-.1))   # elbows point back, not out
            s=other[s]
        # the weight rocks on over the toes, then back, then stands
        self.hip(t1+d*.15,z=-.022,y=.028,x=0,roll=0,yaw=0); self.torso(t1+d*.2,pitch=6,yaw=0); self.hip(t1+d*.75,z=-.012,y=-.010); self.torso(t1+d*.85,pitch=-2); self.hip(t1+d*1.3,y=0,z=-.01); self.torso(t1+d*1.4,pitch=0)
        return self
    def pant(self,t0,t1,every=.6,size=1.0):
        """Heavy breathing on top of the pose at t0: chest and shoulders heave, the mouth opens. size 1 after a sprint, .4 after stairs; it slows down by itself."""
        p=[k for k in sorted(self.ch['torso']) if k[0]<=t0][-1][1] if 'torso' in self.ch else 0; q=[k for k in sorted(self.ch['sho']) if k[0]<=t0][-1] if 'sho' in self.ch else (0,0,0,0,0); t=t0; u=q[1]
        self.torso(t0); self.shoulders(t0)
        while t+every<=t1+.01:
            k=size*(1-.4*(t-t0)/max(.1,t1-t0)); self.torso(t+every*.42,pitch=p-13*k); self.torso(t+every,pitch=p+1); self.shoulders(t+every*.5,up=u+20*k); self.shoulders(t+every,up=u); self.face(t+every*.4,oh=.85*k); self.face(t+every,oh=.15); t+=every; every*=1.06
        return self
    # ---- furniture ----
    def sit(self,t0,t1,back=.36,seat=.42,feet=.05):
        """From standing with the back to a chair `back` metres behind to sitting on it. Bends forward first, reaches back with the hips, lands, then sits up."""
        d=t1-t0; z=self._seat(seat); self.seat=(t1-d*.12,None,seat); self.r0=self.at(t0)
        self.hip(t0); self.torso(t0); self.head(t0)
        self.hip(t0+d*.18,y=-.03,z=-.03,pitch=8); self.hip(t0+d*.5,y=-back*.62,z=z*.45,pitch=26); self.hip(t0+d*.80,y=-back,z=z+.012,pitch=12); self.hip(t0+d*.90,y=-back,z=z-.006,pitch=4); self.hip(t1+.12,y=-back,z=z,pitch=-3)
        self.torso(t0+d*.18,pitch=8); self.torso(t0+d*.55,pitch=24); self.torso(t0+d*.86,pitch=14); self.torso(t1+.10,pitch=-1); self.torso(t1+.4,pitch=2)
        self.head(t0+d*.22,pitch=14); self.head(t0+d*.6,pitch=-8); self.head(t1,pitch=6); self.head(t1+.35,pitch=0)
        return self
    def _seat(self,seat): return seat+.080-.91
    def rise(self,t0,t1,back=.36,seat=.42):
        """From sitting (see sit) to standing: feet are under the knees, the chest goes over them, then up."""
        d=t1-t0; z=self._seat(seat); s=getattr(self,'seat',(0,None,seat)); self.seat=(s[0],t0+d*.30,seat)
        self.hip(t0,y=-back,z=z); self.torso(t0); self.head(t0)
        self.hip(t0+d*.26,y=-back+.015,z=z,pitch=20); self.hip(t0+d*.46,y=-back*.72,z=z*.80,pitch=30); self.hip(t0+d*.74,y=-.05,z=z*.22,pitch=14); self.hip(t0+d*.95,y=.012,z=0,pitch=0); self.hip(t1+.15,y=0,z=-.01)
        self.torso(t0+d*.26,pitch=26); self.torso(t0+d*.46,pitch=28); self.torso(t0+d*.80,pitch=8); self.torso(t1,pitch=-2); self.torso(t1+.3,pitch=0)
        self.head(t0+d*.24,pitch=8); self.head(t0+d*.5,pitch=-14); self.head(t1,pitch=0)
        return self
    def seated(self,back=.36,seat=.42):
        """Begins on the chair."""
        z=self._seat(seat); self.seat=(0,None,seat); self.ch['hip']=[(0,0,-back,z,-3,0,0)]; self.ch['torso']=[(0,2,0,0)]
        for s in 'LR': self.h[s]=[(0,hand(s,'lap'))]
        return self
    # ---- what body.py reads ----
    def keys(self,length,loop):
        c=dict(self.c); per=(loop[1]-loop[0]) if loop else 6.4; c.update(self.ch); c['root']=self.r; c['period']=per; c['breath']=per/max(1,round(per/3.2)); c['drift']=getattr(self,'drift',1.0); c.setdefault('face',[(0,0,.15,0)])
        for s in 'LR': c[s]=[(t,h['on'],h['at'],h['fingers'],h['palm'],h['curl'],h['elbow']) for t,h in sorted(self.h[s],key=lambda q:q[0])]; c['F'+s]=self.f[s]
        for k in ('fingersL','fingersR','foldL','foldR'):
            if k in c: c[k]=sorted(c[k])
        if loop:
            c['seam']=loop
            if loop[1]>=length-.01:   # keys past the end would bend the seam
                for k,v in c.items():
                    if isinstance(v,list) and v and isinstance(v[0],tuple): c[k]=[q for q in v if q[0]<=length+1e-3]
        for k,v in c.items():   # two keys at one moment: the later call wins
            if isinstance(v,list) and v and isinstance(v[0],tuple): c[k]=list({round(q[0],4):q for q in v}.values())
        return c
# ---- things in the room, only for the pictures and the touch checks ----
def box(name,at,size,colour=(.62,.50,.40)): return dict(name=name,at=at,size=size,colour=colour)   # at: middle of the underside
def chair(y=-.36,seat=.42,x=0): return [box('seat',(x,y,seat-.03),(.40,.40,.03)),box('chair back',(x,y-.20,seat+.16),(.38,.02,.24))]+[box('chair leg',(x+a,y+b,0),(.025,.025,seat-.03),(.35,.35,.38)) for a in(-.18,.18) for b in(-.18,.18)]
def desk(y=.21,top=.70,x=0): return [box('desk',(x,y,top-.03),(.62,.42,.03)),*[box('desk leg',(x+a,y+b,0),(.025,.025,top-.03),(.35,.35,.38)) for a in(-.29,.29) for b in(-.19,.19)]]
def machine(y=.62,w=.95,h=1.83,x=0): return [box('machine',(x,y+.35,0),(w,.70,h),(.70,.22,.24))]
def locker(y=.55,x=0): return [box('locker',(x,y+.18,0),(1.4,.36,1.5),(.72,.74,.72))]
def door(x0,x1,y,z0,z1,keys,hinge='left',colour=(.80,.68,.48)):
    """A door that moves: from x0 to x1, front face at y, z0 to z1 high. keys=[(second, degrees open)], 0 shut, 90 straight out towards the person."""
    o=-1 if hinge=='left' else 1; return [dict(box('door',((x0+x1)/2,y+.01,z0),(x1-x0,.02,z1-z0),colour),swing=((min(x0,x1) if o<0 else max(x0,x1),y),[(t,d*o) for t,d in keys]))]
def wall(y=-.2,x=0): return [box('wall',(x,y-.05,0),(2.4,.1,2.4),(.80,.78,.72))]
