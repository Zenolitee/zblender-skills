"""PLAN
Who and why: she is standing around after class, a friend sends something so stupid that she cannot hold the laugh in, and then checks that nobody saw her.
Beats: stands (0) - buzz at her right hip, eyes drop to it (.4) - fishes the phone out (1.0) - reads, neutral, leaning in a little (1.9-2.4)
- it lands: freezes, shoulders up, snort (2.7) - left hand claps over her mouth and she folds forward shaking (3.1-3.9)
- throws the head back up, breathes (4.3) - peeks left and right, did anyone see, hand still near the mouth (4.6-5.2)
- one more look at the screen, a last little giggle (5.6) - pockets it (6.4) - stands, still smiling (7.3).
Weight: centre; to the left while digging the right pocket; to the right while laughing; centre at the end.
"""
from moves import *
NAME='phone_funny'; LENGTH=7.4; CAST='f'
BEATS=[(0,'stands'),(.55,'feels the buzz'),(1.0,'phone out'),(2.3,'reads'),(2.75,'snorts'),(3.55,'folds laughing'),(4.4,'head back'),(4.75,'anyone see?'),(5.2,'other side'),(5.75,'last giggle'),(6.45,'pockets it'),(7.35,'stands')]
CLOSE=[(2.3,'head'),(2.3,'R'),(3.55,'head'),(3.55,'L'),(5.75,'head')]
HOLDS=[('R','phone',.95,6.45)]

def build():
    a=Act()
    # buzz: eyes and head first
    a.head(.2); a.head(.55,pitch=23,yaw=30,roll=6)
    a.hip(.3); a.hip(.9,x=-.03,roll=3.5)
    a.torso(.35); a.torso(.9,pitch=5,yaw=14,roll=-3)
    a.shoulders(.3); a.shoulders(.85,upR=10)
    # into the pocket and out with it
    a.hand('R',.35); a.hand('R',.8,'pocket'); a.hand('R',1.0,dz=-.02,curl=.55)
    a.hand('L',.3); a.hand('L',.85,'rest',dx=-.045,dy=.03); a.hand('L',1.5,'rest',dx=-.04,dy=.03)
    a.hand('R',1.3,on='me',at=(.23,.15,.95),fingers=(-.2,.95,.1),palm=(-1,0,.3),curl=.5,elbow=(.7,-.7,-.2))
    a.hand('R',1.7,'phone',dz=-.02); a.hand('R',2.45,'phone')
    a.head(1.2,pitch=16,yaw=16,roll=0); a.head(1.75,pitch=23,yaw=5,roll=2)
    a.hip(1.6,x=0,roll=0,y=0); a.torso(1.7,pitch=6,yaw=2,roll=0); a.shoulders(1.6,upR=3,fwd=4)
    # reads: leans in a touch, head tips as she works it out
    a.head(2.4,pitch=26,yaw=4,roll=9); a.torso(2.4,pitch=9,yaw=2,roll=1)
    a.face(1.6); a.face(2.4,smile=.15)
    # it lands: small pull back, then the snort
    a.head(2.65,pitch=4,roll=6); a.torso(2.65,pitch=-2); a.shoulders(2.45); a.shoulders(2.7,up=17,fwd=8); a.hip(2.45); a.hip(2.7,z=.006,pitch=-2)
    a.face(2.75,smile=.9,shut=.7,oh=.4)
    # hand over the mouth, folding forward to the right
    a.hand('L',2.45); a.hand('L',2.85,'chest',dy=.11,dx=-.03); a.hand('L',3.15,'mouth')
    a.hand('R',2.75); a.hand('R',3.3,'phone',dx=.09,dz=-.17,dy=-.02)
    a.head(3.15,pitch=8,yaw=-8,roll=-13); a.torso(3.2,pitch=18,yaw=-12,roll=7); a.hip(3.25,x=.035,y=-.07,z=-.055,pitch=12,roll=-4,yaw=-3)
    a.face(3.2,smile=1,shut=1,oh=.2)
    # shaking: shoulders lead, head and trunk follow a moment late
    for i,t in enumerate((3.35,3.55,3.75,3.95)):
        up=i%2
        a.shoulders(t-.04,up=19 if up else 8,fwd=10)
        a.torso(t,pitch=11 if up else 26-i,yaw=-12,roll=7)
        a.head(t+.03,pitch=-2 if up else 10,yaw=-8,roll=-13)
    a.hip(3.95,x=.035,y=-.07,z=-.055,pitch=12,roll=-4)
    # comes up for air, head back past upright
    a.torso(4.35,pitch=-7,yaw=0,roll=0); a.head(4.4,pitch=-17,yaw=-4,roll=-4); a.hip(4.35,x=.02,y=0,z=-.008,pitch=-1,roll=-2,yaw=0)
    a.shoulders(4.3,up=4,fwd=0); a.face(4.4,smile=.9,shut=.3,oh=.4)
    a.hand('L',3.95); a.hand('L',4.4,'mouth',dy=.012,dz=-.015)
    a.hand('R',4.0); a.hand('R',4.45,'phone',dx=.06,dz=-.14)
    # did anyone see? head leads, shoulders sheepish
    a.head(4.7,pitch=6,yaw=-42,roll=-6); a.head(4.9); a.head(5.2,pitch=4,yaw=50,roll=6); a.head(5.35)
    a.torso(4.75,pitch=4,yaw=-10); a.torso(4.95); a.torso(5.3,pitch=4,yaw=14)
    a.shoulders(4.9,up=13,fwd=9); a.face(4.7,smile=.45,shut=0,oh=0)
    a.hand('L',5.0); a.hand('L',5.45,'mouth',dy=.05,dz=-.035)
    # one more look, one more giggle
    a.hand('R',5.3); a.hand('R',5.65,'phone',dx=.04,dz=-.08)
    a.head(5.6,pitch=23,yaw=4,roll=7); a.torso(5.65,pitch=8,yaw=0)
    a.face(5.6,smile=.5); a.face(5.8,smile=1,shut=.8)
    a.shoulders(5.6,up=4); a.shoulders(5.76,up=16); a.shoulders(5.9,up=6); a.shoulders(6.02,up=13); a.shoulders(6.2,up=3)
    a.head(5.85,pitch=18,roll=-4); a.head(6.0,pitch=23,roll=-3)
    a.hand('L',5.95,'mouth',dy=.04,dz=-.03); a.hand('L',6.4,on='me',at=(-.17,.20,.98),fingers=(.15,.8,-.5),palm=(1,0,0),curl=.35,elbow=(-.3,-.9,-.5)); a.hand('L',6.85,'rest')
    # away it goes
    a.hand('R',5.95); a.hand('R',6.2,on='me',at=(.23,.15,.95),fingers=(-.2,.95,.1),palm=(-1,0,.3),curl=.5,elbow=(.7,-.7,-.2)); a.hand('R',6.45,'pocket',dz=-.015,curl=.55); a.hand('R',6.62,'pocket',curl=.35)
    a.head(6.3,pitch=18,yaw=20,roll=2); a.hip(6.35,x=-.022,roll=2.5,pitch=0,z=-.012); a.torso(6.35,pitch=3,yaw=7,roll=-2)
    a.face(6.4,smile=.6,shut=0)
    a.hand('R',7.1,'rest'); a.head(6.95,pitch=-3,yaw=-6,roll=6); a.head(7.35,pitch=0,yaw=0,roll=0)
    a.hip(7.2,x=0,y=0,z=-.01,roll=0,pitch=0,yaw=0); a.torso(7.15,pitch=0,yaw=0,roll=0); a.shoulders(7.0,up=0,fwd=0)
    a.fingers('R',6.6,.3,.3,.3,.3,.3); a.face(7.4,smile=.35)
    return a
