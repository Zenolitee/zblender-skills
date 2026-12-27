"""PLAN
Who and why: she has been waiting for someone at the meeting spot, half hoping and half dreading to be seen looking.
Beats: waits, eyes down, hands together (0) - peeks up to her right for him (1.3-2.5) - not him, ducks back down,
shoulders in (2.9) - shifts weight to the left leg (3.5) - right hand tucks hair by the ear, head tilts (4.4-5.3) -
hand goes back (6.0) - small rise on the toes with a second peek to her left (6.6) - sinks and settles (7.4-8.4).
Weight: starts a little on the right, to the left at 3.5, back at 7.4. Eyes lead, hands .1-.3 s later.
Loop: 0 to 8.4, first and last pose the same.
"""
from moves import *
NAME='idle_shy'; LENGTH=8.4; CAST='f'; LOOP=(0,8.4); ENDS=(None,None)
BEATS=[(0,'waits'),(1.8,'peeks right'),(3.0,'ducks'),(3.8,'weight left'),(4.9,'tucks hair'),(6.0,'hand back'),(6.7,'on toes, peeks left'),(7.8,'settles')]
CLOSE=[(.3,'L'),(1.8,'head'),(4.9,'head'),(4.9,'R')]

TUCK=dict(curl=.45,elbow=(.3,-.45,-.85))

def clasp(a,t,side='LR',**k):
    for q in side: e=TUCK['elbow']; a.hand(q,t,'front',dx=(-.012 if q=='R' else .012),dz=-.045+k.get('dz',0),dy=.018+k.get('dy',0),curl=TUCK['curl'],elbow=(e[0] if q=='R' else -e[0],e[1],e[2]))

def base(a,t):
    a.hip(t,x=.022,y=0,z=-.012,pitch=0,yaw=0,roll=-2.5); a.torso(t,pitch=4,yaw=0,roll=1.5)
    a.head(t,pitch=15,yaw=-4,roll=5); a.shoulders(t,up=3,fwd=9)
    clasp(a,t)

def build():
    a=Act(stance=dict(dx=.055,dyaw=-2))
    base(a,0)
    # peek to her right: eyes first, then trunk; shoulders creep up with hope
    a.head(.9); a.head(1.3,pitch=-4,yaw=34,roll=-4); a.head(2.45,pitch=-6,yaw=38,roll=-5)
    a.torso(1.05); a.torso(1.55,pitch=0,yaw=11,roll=-1); a.torso(2.5)
    a.hip(1.05); a.hip(1.6,yaw=4,z=-.006); a.hip(2.55)
    a.shoulders(1.0); a.shoulders(1.6,up=8,fwd=6); a.shoulders(2.5)
    a.hand('LR',1.15); clasp(a,1.7,dz=.045); a.hand('LR',2.55)
    # not him: ducks, smaller than before
    a.head(2.8,pitch=24,yaw=-8,roll=8); a.head(3.25,pitch=21,yaw=-6,roll=7)
    a.shoulders(2.95,up=14,fwd=15); a.shoulders(3.45)
    a.torso(2.95,pitch=9,yaw=-3,roll=1); a.torso(3.4)
    a.hip(3.0,yaw=-2,z=-.022); clasp(a,3.0,dz=-.008,dy=.012); a.hand('LR',3.4)
    # weight over to the left leg
    a.hip(3.9,x=-.045,yaw=-4,z=-.016,roll=5.5); a.torso(4.05,pitch=4,yaw=0,roll=-3); a.shoulders(4.0,up=4,fwd=9)
    # right hand tucks the hair back, left stays low holding itself
    a.head(3.55); a.head(4.3,pitch=9,yaw=-12,roll=-11); a.head(4.9,pitch=11,yaw=-15,roll=-14); a.head(5.35)
    a.hand('L',3.7); clasp(a,4.4,'L',dz=.02)
    a.hand('R',3.6); a.hand('R',4.15,'chest',dx=.06,dy=.07,dz=-.05); a.hand('R',4.75,'ear',dz=-.005)
    a.hand('R',5.05,'ear',dy=-.035,dz=-.035); a.hand('R',5.3)
    a.hand('R',5.72,'chest',dx=.17,dy=.11,dz=-.09,curl=.35,fingers=(-.2,.5,.3)); a.hand('L',5.5); clasp(a,6.05,'L'); clasp(a,6.2,'R')
    a.head(5.9,pitch=17,yaw=-2,roll=2); a.torso(5.3); a.torso(5.9,pitch=5,yaw=-2,roll=-1)
    # one more look, the other way, up on her toes
    a.hip(6.05); a.hip(6.65,x=-.008,z=.03,roll=0,yaw=-3); a.hip(7.05)
    a.heel('LR',6.15,6.6,28); a.heel('LR',7.05,7.5,0)
    a.head(6.1); a.head(6.42,pitch=1,yaw=-29,roll=6); a.head(7.0,pitch=-2,yaw=-34,roll=3)
    a.torso(6.3); a.torso(6.85,pitch=4,yaw=-13,roll=1.5); a.torso(7.1)
    a.shoulders(6.15); a.shoulders(6.65,up=9,fwd=5); a.shoulders(7.0)
    a.hand('LR',6.45); clasp(a,6.85,dz=.04); a.hand('LR',7.1)
    # sinks back: a small sigh past the rest pose, then settles into the start
    a.head(7.55,pitch=20,yaw=0,roll=7); a.shoulders(7.5,up=0,fwd=12); a.torso(7.6,pitch=7,yaw=0,roll=1)
    a.hip(7.55,x=.028,z=-.02,roll=-3,yaw=0); clasp(a,7.6,dz=-.008,dy=.015)
    a.face(.9,smile=.15); a.face(1.6,smile=.3,oh=.15); a.face(2.9,smile=.05,oh=0); a.face(4.4,smile=.15); a.face(5.0,smile=.35); a.face(6.2,smile=.15); a.face(8.4,smile=.15,oh=0)
    base(a,8.4)
    return a
