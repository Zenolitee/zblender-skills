"""PLAN
Who and why: he is waiting for his running partner, late again, and his legs want to start without her.
Beats: bounces on the balls of his feet, loose fists (0-1.7) - hooks his right arm across the chest and twists
into a stretch, still pumping one heel (2.0-3.0) - up on tiptoe, hand as a visor, scans right then left (3.6-4.6)
- not coming: two quick punches at the air, left then right (5.1-5.6) - a hop and shakes his hands out,
rolls the neck (6.2-7.0) - back into the bounce (7.2-8.4).
Weight: swaps sides with every bounce; left leg in the stretch; both toes for the look; forward into the punches.
Leads: eyes before the look and the punches, left hand before the right, arms trail the hips by .08 s.
Loop: 0 to 8.4, first and last pose the same.
"""
from moves import *
NAME='idle_sporty'; LENGTH=8.4; CAST='m'; LOOP=(0,8.4); ENDS=(None,None); JUMPS=True; HITS=[5.15,5.5]
BEATS=[(.2,'bounces'),(.63,'other foot'),(2.45,'arm stretch'),(3.75,'looks right'),(4.45,'looks left'),(5.15,'jab'),(5.5,'cross'),(6.2,'hop'),(6.6,'shakes out'),(7.6,'bouncing again')]
CLOSE=[(2.45,'L'),(3.75,'head'),(5.15,'L'),(5.55,'R'),(6.6,'R')]

def loose(a,s,t,dz=0,dy=0,dx=0,k=.75):
    o=1 if s=='R' else -1
    a.hand(s,t,on='me',at=(o*(.215+dx),.13+dy,.90+dz),fingers=(-.1*o,.75,-.65),palm=(-o,0,0),curl=k,elbow=(.3*o,-1,-.1))

def down(a,t,side):   # side: +1 weight right, -1 weight left
    a.hip(t,x=.028*side,y=0,z=-.05,pitch=5,yaw=4*side,roll=-3*side)

def up(a,t):
    a.hip(t,x=0,y=0,z=.018,pitch=1,yaw=0,roll=0)

def base(a,t):
    down(a,t,1); a.torso(t,pitch=6,yaw=-4,roll=2); a.head(t,pitch=-3,yaw=5,roll=-3); a.shoulders(t,up=3,fwd=2)
    loose(a,'L',t,dz=-.02); loose(a,'R',t,dz=-.02); a.face(t,smile=.35,oh=0,shut=0)

def bounce(a,t,side,p=.42):
    """From the down pose at t to the next down pose at t+p, weight to the other side."""
    up(a,t+p*.5); down(a,t+p,side)
    a.heel('LR',t,t+p*.5,26); a.heel('LR',t+p*.55,t+p,4)
    a.torso(t+p*.6,pitch=2,yaw=0,roll=0); a.torso(t+p+.03,pitch=7,yaw=-4*side,roll=2*side)
    a.head(t+p*.55,pitch=-7,roll=0); a.head(t+p+.06,pitch=-1,roll=-4*side)
    a.shoulders(t+p*.62,up=10); a.shoulders(t+p+.06,up=1)
    for s,l in (('L',.02),('R',.06)):
        loose(a,s,t+p*.5+l,dz=.075,dx=.015); loose(a,s,t+p+l,dz=-.025)

def build():
    a=Act(stance=dict(dx=.11,dyaw=10))
    base(a,0); a.heel('LR',0,.001,4)
    for i,side in enumerate((-1,1,-1,1)): bounce(a,i*.42,side)
    # stretch: right arm straight across, left forearm hooks it, trunk turns away from it
    a.hip(2.1,x=-.05,z=-.03,pitch=0,yaw=-6,roll=5); a.hip(2.55,x=-.052,z=-.02); a.hip(3.0,x=-.045,z=-.035)
    a.torso(2.05,pitch=-2,yaw=-16,roll=-3); a.torso(2.55,pitch=-4,yaw=-30,roll=-4); a.torso(2.95,pitch=-3,yaw=-27,roll=-3)
    a.head(2.0,pitch=2,yaw=14,roll=4); a.head(2.5,pitch=-6,yaw=34,roll=9); a.head(2.95,pitch=-5,yaw=30,roll=8)
    a.shoulders(2.1,upR=4,upL=8,fwdR=20,fwdL=8); a.shoulders(2.95)
    a.hand('R',1.92,on='me',at=(.10,.34,1.06),fingers=(-.6,.8,0),palm=(-.4,-.4,-.8),curl=.45,elbow=(.7,-.3,-.7))
    across=dict(on='chest',at=(-.24,.17,-.01),fingers=(-1,.12,0),palm=(0,-1,0),curl=.55,elbow=(.25,.1,-1))
    a.hand('R',2.2,**across); a.hand('R',2.55,dx=-.025); a.hand('R',2.95)
    a.hand('L',2.0,on='me',at=(-.16,.27,.96),fingers=(.3,1,.2),palm=(1,0,0),curl=.4,elbow=(-.5,-.3,-1))
    hook=dict(on='chest',at=(.035,.235,-.04),fingers=(.6,.1,.8),palm=(0,-1,0),curl=.4,elbow=(-.45,.2,-1))
    a.hand('L',2.32,**hook); a.hand('L',2.55,dy=-.035); a.hand('L',2.98)
    # the right heel keeps pumping
    for t in (2.15,2.55): a.heel('R',t,t+.18,24); a.heel('R',t+.2,t+.36,4)
    a.face(2.5,smile=.15,shut=.35); a.face(3.0,smile=.25,shut=0)
    # up on tiptoe, hand over the eyes: right, then left
    a.hip(3.15,x=0,z=-.05,yaw=0,roll=0,pitch=3); a.hip(3.6,x=.02,z=.022,pitch=4,roll=-2); a.hip(4.05,x=0,z=.008)
    a.hip(4.45,x=-.025,z=.022,roll=2); a.hip(4.75,x=0,z=-.02,roll=0)
    a.heel('LR',3.15,3.65,24); a.heel('LR',4.55,4.95,4)
    a.head(3.2,pitch=0,yaw=4,roll=0); a.head(3.45,pitch=-9,yaw=34,roll=-3); a.head(3.95,pitch=-10,yaw=38)
    a.head(4.25,pitch=-9,yaw=-34,roll=3); a.head(4.6,pitch=-8,yaw=-36)
    a.torso(3.25,pitch=5,yaw=0,roll=0); a.torso(3.65,pitch=10,yaw=18,roll=-2); a.torso(4.0,pitch=10,yaw=20)
    a.torso(4.42,pitch=10,yaw=-15,roll=2); a.torso(4.68,pitch=8,yaw=-15)
    a.shoulders(3.55,upR=8,upL=2,fwdR=4,fwdL=0); a.shoulders(4.6)
    visor=dict(on='head',at=(.085,.13,.075),fingers=(-.9,.3,.15),palm=(0,-.2,-1),curl=.1,elbow=(1,.05,-.35))
    a.hand('L',3.28,on='me',at=(-.24,.20,1.0),fingers=(.1,.7,-.6),palm=(1,0,0),curl=.4,elbow=(-.8,-.6,-.6))
    a.hand('R',3.22,on='me',at=(.22,.27,1.15),fingers=(-.3,.6,.7),palm=(-.5,0,-.8),curl=.3,elbow=(.9,-.2,-.6))
    a.hand('R',3.55,**visor); a.hand('R',3.98)
    a.hand('R',4.45,on='me',at=(.24,.14,.98),fingers=(-.15,.7,-.6),palm=(-1,0,0),curl=.75,elbow=(.5,-1,-.3))
    a.hand('L',3.6,'hip'); a.hand('L',4.5,'hip')
    a.face(3.5,smile=.15,oh=.3); a.face(4.5,oh=.2,smile=.1); a.face(4.85,oh=0,smile=.5)
    # guard, a small draw back, left, right
    def guard(s,t,dz=0):
        o=1 if s=='R' else -1
        a.hand(s,t,on='me',at=(o*.11,.22-o*.03,1.22+dz),fingers=(-.15*o,.45,.9),palm=(-o,-.1,0),curl=1,elbow=(.12*o,-.3,-1))
    def punch(s,t):
        o=1 if s=='R' else -1
        a.hand(s,t,on='me',at=(-.02+o*.03,.50,1.29),fingers=(-.12*o,1,.06),palm=(-.25*o,0,-1),curl=1,elbow=(.35*o,-.2,-1))
    a.head(4.85,pitch=-3,yaw=0,roll=0); a.head(5.15,pitch=2,yaw=-6); a.head(5.5,pitch=2,yaw=6); a.head(5.75,pitch=-2,yaw=0)
    # one finger channel for the whole clip: half closed bouncing, fists for the punches, open in the shake-out
    for t,k in ((0,.7),(4.6,.7),(4.88,1.15),(5.8,1.15),(6.15,.7),(6.42,.12),(6.95,.12),(7.25,.7),(8.4,.7)): a.fingers('LR',t,thumb=k*.7,index=k,middle=k,ring=k,little=k,fold=min(1,k))
    for t,k in ((3.0,.7),(3.5,.1),(3.98,.1),(4.45,.7)): a.fingers('R',t,thumb=k*.7,index=k,middle=k,ring=k,little=k)   # flat hand over the eyes
    guard('L',4.88); guard('R',4.95); guard('R',5.2,dz=-.01)
    punch('L',5.12); punch('L',5.2); guard('L',5.4,dz=-.01); guard('L',5.7)
    a.hand('R',5.3); punch('R',5.5); punch('R',5.6); guard('R',5.82)
    a.hip(4.95,x=.035,y=-.02,z=-.055,yaw=-8,pitch=4); a.hip(5.14,x=-.02,y=.02,z=-.045,yaw=8,pitch=5)
    a.hip(5.3,x=0,y=0,z=-.05,yaw=0); a.hip(5.5,x=-.02,y=.035,z=-.045,yaw=-14,pitch=7); a.hip(5.78,x=0,y=0,z=-.055,yaw=0,pitch=6)
    a.torso(4.95,pitch=6,yaw=-6,roll=0); a.torso(5.16,pitch=7,yaw=16); a.torso(5.3,pitch=6,yaw=2)
    a.torso(5.52,pitch=9,yaw=-24,roll=-3); a.torso(5.8,pitch=7,yaw=0,roll=0)
    a.shoulders(4.95,up=8,fwd=8); a.shoulders(5.15,upL=10,fwdL=22,fwdR=0); a.shoulders(5.52,upR=10,fwdR=22,fwdL=0); a.shoulders(5.8,up=4,fwd=3)
    a.face(5.1,smile=.1,oh=.45); a.face(5.3,oh=.15); a.face(5.5,oh=.55); a.face(5.9,oh=0,smile=.6)
    # one hop, then shakes out the hands and rolls the neck
    a.hip(5.98,z=-.085,pitch=10); a.hip(6.17,z=.075,pitch=0); a.hip(6.4,z=-.075,pitch=7); a.hip(6.62,z=0,pitch=2)
    for s in 'LR': a.step(s,6.04,6.35,to=6.35,lift=.075,heel=4)
    a.torso(6.0,pitch=12); a.torso(6.2,pitch=-3); a.torso(6.45,pitch=10); a.torso(6.75,pitch=1,yaw=0,roll=0)
    a.shoulders(6.2,up=16,fwd=0); a.shoulders(6.45,up=0)
    a.head(6.05,pitch=2); a.head(6.4,pitch=4,yaw=-6,roll=-10); a.head(6.65,pitch=-10,yaw=0,roll=-16); a.head(6.95,pitch=-10,roll=15); a.head(7.2,pitch=2,roll=4)
    for s,l in (('L',0),('R',.07)):
        loose(a,s,6.18+l,dz=.20,dx=.07)
        for i,t in enumerate((6.42,6.55,6.68,6.81,6.94)): loose(a,s,t+l,dz=(-.13 if i%2==0 else .0),dx=(.0 if i%2==0 else .11),dy=-.05,k=.1)
    a.hip(6.8,x=.03,z=-.025,roll=-3); a.hip(7.0,x=-.03,z=-.02,roll=3)
    a.face(6.4,shut=.7,smile=.3); a.face(6.95,shut=.7); a.face(7.2,shut=0,smile=.35)
    # back into the bounce; the last down pose is the first
    down(a,7.14,-1); loose(a,'L',7.2,dz=-.025); loose(a,'R',7.24,dz=-.025); a.torso(7.14,pitch=7,yaw=4,roll=-2); a.shoulders(7.14,up=2,fwd=2)
    for i,side in enumerate((1,-1,1)): bounce(a,7.14+i*.42,side)
    loose(a,'R',.07,dz=-.02); loose(a,'R',8.33,dz=-.02); loose(a,'L',.07,dz=-.02); loose(a,'L',8.33,dz=-.02)
    base(a,8.4)
    for k in list(a.ch): a.ch[k]=[q for q in a.ch[k] if q[0]<=8.4]
    for s in 'LR': a.h[s]=[q for q in a.h[s] if q[0]<=8.4]
    return a
