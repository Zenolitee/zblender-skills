"""PLAN
Who and why: they have just heard they both passed; A throws her hand up before she has said a word, B catches on,
they slap it hard enough to sting, B shakes her hand out while A pulls a small "yes" and they laugh.
Beats: stand - A looks up, grins (.35) - A winds up, knees dip, hand back by her ear; B follows .15 s later (.95)
- slap, both up on their toes (1.32) - hands bounce apart (1.55) - B shakes her stinging hand, A pumps a fist (2.15)
- both laugh, A leans in, B tips back (2.8) - settle (3.6) - stand (4.3).
Weight: A right leg in the wind-up, then forward into the slap; B stays back longer and then comes in.
Who leads: A's eyes, then A's hand; B's head, then B's hand. Only the contact is shared.
Distance .72 m face to face; hands meet between them at 1.45 m.
"""
from moves import *
NAME='high_five'; LENGTH=4.3; CAST='ff'
D=.36; HZ=1.45; HIT=1.32
BEATS=[(0,'stand'),(.45,'A grins'),(.98,'wind up'),(1.32,'slap'),(1.56,'bounce off'),(2.15,'ow / yes!'),(2.85,'laugh'),(4.3,'stand')]
CLOSE=[(1.32,'R'),(1.32,'head'),(2.15,'BR'),(2.25,'R'),(2.85,'head')]
TOUCH=[(1.32,'R',(0,-.011,1.45)),(1.32,'BR',(0,.011,1.45))]
HITS=[1.32]

UP=dict(on='me',fingers=(0,-.1,1),palm=(-.3,1,0),elbow=(.6,-.3,-1))
def slap(a):
    a.hand('R',HIT-.10,at=(.08,D-.20,HZ+.03),curl=.05,**UP); a.hand('R',HIT-.02,at=(0,D-.009,HZ),curl=.02,**UP); a.hand('R',HIT+.02,at=(0,D-.009,HZ),curl=.02,**UP); a.hand('R',HIT+.12,at=(.06,D-.13,HZ+.01),curl=.08,**UP)

def build():
    a=Act(y=-D); b=Act(y=D,yaw=180)
    # ---- A: starts it ----
    a.head(.12); a.head(.4,pitch=-7,yaw=0,roll=6); a.face(.15); a.face(.45,smile=.8)
    a.hip(.4); a.hip(.95,x=.04,y=-.045,z=-.05,yaw=10,roll=-4,pitch=2)
    a.torso(.45); a.torso(1.0,pitch=-6,yaw=18,roll=4)
    a.shoulders(.45); a.shoulders(.95,upR=12,fwdR=0)
    a.fingers('R',.5,.3,.3,.3,.3,.3); a.fingers('R',.95,.1,.05,.05,.05,.05)
    a.hand('R',.45); a.hand('R',.72,'wave',dx=-.02,dy=-.04,dz=-.22)
    a.hand('R',1.02,on='me',at=(.28,-.09,1.57),fingers=(.1,-.3,1),palm=(-.2,1,0),curl=.1,elbow=(1,-.3,-.45))
    a.hand('L',.6); a.hand('L',1.05,'rest',dx=-.07,dy=.14,dz=.14,curl=.6)
    # into it
    a.head(1.0,pitch=-4,yaw=-6,roll=6); a.head(HIT,pitch=-9,yaw=-12,roll=8)
    a.hip(HIT,x=-.02,y=.045,z=.012,yaw=-8,roll=1,pitch=3); a.heel('LR',1.08,HIT,16)
    a.torso(HIT,pitch=8,yaw=-14,roll=-3); a.shoulders(HIT,upR=14,fwdR=14)
    slap(a)
    a.hand('L',HIT+.06,'rest',dx=-.11,dy=-.07,dz=.1,curl=.5)
    a.face(1.2,smile=1); a.face(HIT,smile=1,oh=.4)
    # bounce off, then pull it down into a "yes"
    a.hand('R',1.56,on='me',at=(.17,.23,1.43),fingers=(.1,-.2,1),palm=(-.1,1,0),curl=.1,elbow=(.9,-.3,-.5))
    a.heel('LR',1.5,1.75,0)
    a.hip(1.6,x=0,y=0,z=-.008,yaw=0,roll=0,pitch=0); a.torso(1.62,pitch=-4,yaw=4,roll=0); a.head(1.65,pitch=-2,yaw=0,roll=0)
    a.fingers('R',1.6,.1,.1,.1,.1,.1); a.fingers('R',2.0,.6,.9,.95,1,1,fold=1)
    a.hand('R',1.9,'fist',dx=.12,dy=.01,dz=.22); a.hand('R',2.12,'fist',dx=.07,dy=.03,dz=-.06); a.hand('R',2.45,'fist',dx=.07,dy=.03,dz=-.05)
    a.hand('L',1.75); a.hand('L',2.2,'rest',dx=-.05,dy=.05,dz=.05,curl=.7)
    a.hip(2.14,x=.025,z=-.045,roll=-3); a.torso(2.14,pitch=10,yaw=-8); a.head(1.9,pitch=-9,yaw=0,roll=0); a.head(2.12,pitch=4,yaw=0,roll=-5); a.head(2.35,pitch=3,roll=-4); a.shoulders(2.14,upR=3,fwdR=6,upL=6)
    a.face(1.7,oh=0); a.face(2.14,smile=1,shut=1); a.face(2.45,shut=0)
    # laughs, leaning in, then stands
    a.head(2.5,pitch=-6,yaw=0,roll=8); a.head(2.85,pitch=5,yaw=0,roll=9); a.head(3.2,pitch=4,yaw=0,roll=6)
    a.torso(2.5,pitch=3,yaw=0); a.torso(2.85,pitch=9,yaw=-2,roll=3); a.torso(3.25,pitch=4,yaw=0,roll=0)
    a.hip(2.85,x=.0,y=-.03,z=-.03,pitch=6,roll=0); a.hip(3.4,y=0,z=-.008,pitch=0)
    a.shoulders(2.6,up=4,fwd=2); a.shoulders(2.75,up=14); a.shoulders(2.9,up=5); a.shoulders(3.05,up=12); a.shoulders(3.5,up=0,fwd=0)
    a.hand('R',2.9,'belly',dy=.05,dx=.04,curl=.4); a.hand('L',2.5); a.hand('L',3.0,'rest',dx=-.03,dy=.05,dz=.03)
    a.fingers('R',2.9,.3,.4,.45,.5,.55)
    a.hand('R',3.2); a.hand('R',3.85,'rest'); a.hand('L',3.7,'rest')
    a.face(2.8,smile=1,shut=1,oh=.35); a.face(3.3,shut=0,oh=0); a.face(4.0,smile=.5)
    a.head(3.8,pitch=0,yaw=0,roll=0); a.torso(3.85,pitch=0); a.hip(3.9,x=0,y=0,z=-.01)
    # ---- B: catches on, answers, and it stings ----
    b.head(.35); b.head(.6,pitch=-5,yaw=0,roll=-4); b.head(.85,pitch=-9,roll=-6); b.face(.4); b.face(.75,smile=.5,oh=.35); b.face(1.05,smile=1,oh=0)
    b.hip(.65); b.hip(1.12,x=.02,y=-.03,z=-.035,yaw=5,roll=-2)
    b.torso(.7); b.torso(1.14,pitch=-4,yaw=12)
    b.shoulders(.7); b.shoulders(1.1,upR=10)
    b.fingers('R',.7,.3,.3,.3,.3,.3); b.fingers('R',1.12,.1,.05,.05,.05,.05)
    b.hand('R',.65); b.hand('R',.92,'wave',dx=-.05,dy=-.02,dz=-.28)
    b.hand('R',1.14,on='me',at=(.24,.07,1.40),fingers=(.05,-.15,1),palm=(-.1,1,0),curl=.1,elbow=(.9,-.3,-.55))
    b.head(HIT,pitch=-8,yaw=-10,roll=-6)
    b.hip(HIT,x=-.01,y=.04,z=.008,yaw=-6,roll=0,pitch=2); b.heel('LR',1.14,HIT+.02,11)
    b.torso(HIT,pitch=6,yaw=-11,roll=-2); b.shoulders(HIT,upR=13,fwdR=12)
    slap(b)
    b.hand('L',.9); b.hand('L',HIT+.1,'rest',dx=-.09,dy=.02,dz=.09)
    # the hand is knocked back, comes down, and she shakes it out
    b.hand('R',1.52,on='me',at=(.21,.14,1.36),fingers=(.15,-.35,1),palm=(0,1,-.2),curl=.15,elbow=(.9,-.4,-.4))
    b.heel('LR',1.55,1.82,0)
    b.hip(1.7,x=-.02,y=-.035,z=-.025,yaw=4,pitch=0,roll=2); b.torso(1.72,pitch=-3,yaw=8); b.head(1.62,pitch=-4,yaw=0,roll=0)
    b.face(1.55,oh=.7,smile=.3,shut=.7)
    out=dict(on='me',fingers=(-.45,.9,.05),palm=(-.45,0,-.9),elbow=(.8,-.6,-.45),curl=.15)
    b.hand('R',1.9,at=(.24,.22,1.14),**out)
    for k,(t,dz) in enumerate(((2.02,-.07),(2.14,.05),(2.26,-.06),(2.38,.04),(2.50,-.03))):
        b.hand('R',t,at=(.24,.22,1.15+dz*1.9),**dict(out,fingers=(-.45,.9,-.15 if dz<0 else .2)))
    b.shoulders(1.9,upR=8,fwdR=8); b.shoulders(2.5,upR=8,fwdR=8)
    b.hip(2.2,x=-.03,y=-.03,z=-.04,pitch=4); b.torso(2.05,pitch=12,yaw=-7,roll=-4); b.head(1.98,pitch=17,yaw=10,roll=-8); b.head(2.22,pitch=13,yaw=8,roll=-9)
    b.hand('L',1.7); b.hand('L',2.25,'belly',dx=-.04,dy=.02,curl=.35)
    # looks up and laughs, tipping back
    b.head(2.5,pitch=-3,yaw=0,roll=-6); b.head(3.0,pitch=-8,roll=-9); b.head(3.45,pitch=2,roll=-4)
    b.torso(2.6,pitch=2,yaw=0,roll=0); b.torso(3.0,pitch=-4,yaw=3,roll=-3); b.torso(3.5,pitch=2,yaw=0,roll=0)
    b.hip(2.95,x=-.025,y=-.025,z=-.015,pitch=-2,yaw=0,roll=4); b.hip(3.6,x=0,y=0,z=-.008,pitch=0,roll=0)
    b.face(2.3,smile=.6,shut=0,oh=0); b.face(2.9,smile=1,shut=1,oh=.5); b.face(3.45,shut=0,oh=0); b.face(4.1,smile=.5)
    b.shoulders(2.9,up=13,fwd=0); b.shoulders(3.05,up=6); b.shoulders(3.2,up=12); b.shoulders(3.7,up=0,fwd=0)
    b.hand('R',2.95,'chest',dx=.03,dy=.04,curl=.3); b.hand('R',3.4,'chest',dx=.03,dy=.04)
    b.fingers('R',2.95,.3,.3,.35,.4,.4)
    b.hand('R',3.7,'rest',dx=.04,dy=.11,dz=.1); b.hand('R',4.12,'rest'); b.hand('L',3.1); b.hand('L',3.55,'rest',dx=-.08,dy=.10,dz=.08); b.hand('L',3.95,'rest')
    b.head(4.0,pitch=0,yaw=0,roll=0); b.torso(4.0,pitch=0)
    return a,b
