"""Who and why: she ran the last steps shouting for the bus, watched it pull away anyway, and is cross with it and with herself.
Beats: .0 stands / .55 hurries, right arm up "wait!" / 1.35 pulls up on her toes, waves once more / 2.1 eyes follow the bus off to the right,
arm still out / 2.75 gives up: arm falls, whole back sags, head hangs / 3.45 winds up, fists, shoulders to the ears /
3.75 stamps, arms thrown down / 4.55 hand on hip, head back, long huff / 5.5 one more sour glance after it, shake of the head / 6.4 stands.
Weight: forward while hurrying; rocks on the toes; sinks on both; to the left to lift the right foot; drops onto the right with the stamp; left hip cocked for the huff.
Leads: eyes before the arm, head before the trunk; right hand before left."""
from moves import *
NAME='missed_bus'; LENGTH=6.6; CAST='f'
BEATS=[(0,'stands'),(.8,'wait!'),(1.6,'still waving'),(2.3,'watches it go'),(3.05,'sags'),(3.55,'winds up'),(3.75,'foot down'),(4.05,'stamped'),(4.75,'huffs'),(5.55,'sour glance')]
CLOSE=[(.9,'R'),(3.55,'R'),(3.9,'head'),(4.75,'L'),(4.75,'head')]
HITS=[3.74]

def build():
    a=Act()
    # hurries after it, eyes first, arm shoots up
    a.head(.08); a.head(.28,pitch=-6,yaw=8)
    a.walk(.15,1.42,y=.52,stride=.3,arms=False)
    up=dict(on='me',at=(.38,.24,1.48),fingers=(.25,.3,1),palm=(0,1,0),curl=.05,elbow=(1,-.1,-.4))
    a.hand('R',.2); a.hand('R',.48,on='me',at=(.22,.24,1.13),fingers=(0,.8,.5),palm=(-.6,.7,0),curl=.15,elbow=(.8,-.3,-.6))
    a.hand('R',.76,**up); a.hand('R',.98,dx=-.11,dz=.01); a.hand('R',1.2,dx=.09); a.hand('R',1.42,dx=-.11); a.hand('R',1.62,dx=.07,dz=-.02)
    # the other arm pumps with the steps
    a.hand('L',.3); a.hand('L',.65,on='me',at=(-.22,.20,.98),fingers=(.1,.9,-.3),palm=(1,0,0),curl=.7,elbow=(-.6,-1,-.3))
    a.hand('L',1.05,on='me',at=(-.24,-.06,.88),fingers=(0,.45,-.9),palm=(1,0,0),curl=.6,elbow=(-.5,-1,.2)); a.hand('L',1.55,'rest',dx=-.05)
    a.shoulders(.2); a.shoulders(.75,upR=14,upL=6); a.face(.3); a.face(.7,oh=.8,smile=0); a.face(1.4,oh=.5); a.face(1.9,oh=.25)
    # it does not stop: the head goes with it, the arm is left hanging in the air
    a.head(1.0,pitch=-10,yaw=4); a.head(1.55,pitch=-8,yaw=10); a.head(2.25,pitch=-4,yaw=46,roll=3); a.head(2.5,pitch=-3,yaw=48)
    a.torso(1.75,yaw=0); a.torso(2.35,yaw=18,pitch=3)
    a.hand('R',2.3,on='me',at=(.46,.28,1.22),fingers=(.6,.7,.1),palm=(-.3,0,-1),curl=.2,elbow=(.8,-.3,-.6)); a.hand('R',2.5,dz=-.02)
    # gives up: a breath in, then everything drops
    a.shoulders(2.45,up=3); a.shoulders(2.65,up=17); a.shoulders(3.05,up=0,fwd=14)
    a.torso(2.55,pitch=-4); a.torso(3.05,pitch=20,yaw=3)
    a.hip(2.3); a.hip(2.6,z=0); a.hip(3.05,x=0,y=-.04,z=-.045,pitch=7)
    a.head(2.75,pitch=4,yaw=36); a.head(3.12,pitch=32,yaw=4,roll=-4)
    a.face(2.55,oh=.1); a.face(2.7,oh=.6,shut=.3); a.face(3.1,oh=.2,shut=1,smile=0)
    a.hand('R',2.72); a.hand('R',3.02,'rest',dx=-.02,dy=.07); a.hand('R',3.2,'rest')
    a.hand('L',2.75); a.hand('L',3.14,'rest',dy=.07); a.hand('L',3.3,'rest')
    # winds up: fists come up, shoulders to the ears, weight to the left, right foot off the floor
    fist=dict(on='me',fingers=(0,.6,.8),palm=(-1,0,0),curl=1.0,elbow=(1,-.6,-.2))
    a.hand('R',3.55,at=(.22,.23,1.28),**fist); a.hand('L',3.62,on='me',at=(-.22,.23,1.26),fingers=(0,.6,.8),palm=(1,0,0),curl=1.0,elbow=(-1,-.6,-.2))
    for s in 'LR': a.fingers(s,3.2,.3,.3,.33,.35,.38); a.fingers(s,3.5,.8,1.1,1.15,1.15,1.15,fold=1)
    a.shoulders(3.55,up=21,fwd=4); a.torso(3.55,pitch=-4,yaw=0); a.head(3.55,pitch=-10,yaw=-4,roll=3)
    a.hip(3.3); a.hip(3.55,x=-.045,y=0,z=-.01,roll=4,pitch=0)
    a.face(3.5,shut=1,oh=.05)
    l=a.f['R'][-1]; X,Y,yaw=l[1],l[2],l[4]
    a._put('R',(3.3,X,Y,0,yaw,0),(3.56,X+.02,Y+.03,  .18,yaw,16),(3.63,X+.02,Y+.03,.185,yaw,10),(3.74,X+.02,Y+.02,0,yaw,0))
    # stamp: arms punch straight down beside her, trunk and head snap forward
    down=dict(fingers=(0,.25,-1),curl=1.0)
    a.hand('R',3.76,on='me',at=(.31,-.02,.78),palm=(-1,0,0),elbow=(1,-.8,0),**down); a.hand('L',3.85,on='me',at=(-.31,-.02,.78),palm=(1,0,0),elbow=(-1,-.8,0),**down)
    a.shoulders(3.78,up=2,fwd=6); a.torso(3.82,pitch=17); a.head(3.86,pitch=8,yaw=-14,roll=-7)
    a.hip(3.76,x=.015,z=-.055,roll=-2,pitch=6); a.hip(3.95,z=-.035)
    a.face(3.76,shut=1,oh=.7); a.face(4.05,shut=.6,oh=.2)
    a.head(4.0,yaw=12,roll=4); a.head(4.14,yaw=-6,roll=-2); a.shoulders(4.05,up=8); a.torso(4.1,pitch=14)
    a.hand('R',4.1,dz=.015); a.hand('L',4.12,dz=.015)
    # huff: left hand to the hip, chin up to the sky
    for s in 'LR': a.fingers(s,4.15,.8,1.1,1.15,1.15,1.15,fold=1); a.fingers(s,4.55,.3,.3,.33,.35,.38)
    a.hand('L',4.35,on='me',at=(-.25,.08,.86),fingers=(.2,.6,-.75),palm=(1,0,0),curl=.3,elbow=(-1,-.6,-.6))
    a.hand('L',4.6,'hip'); a.hand('L',5.95,'hip')
    a.hand('R',4.6,'rest',dx=.055)
    a.hip(4.55,x=.045,y=0,z=-.018,roll=-6,pitch=0,yaw=-4)
    a.torso(4.55,pitch=-8,roll=4); a.shoulders(4.45,up=19,fwd=0); a.shoulders(4.95,up=0,fwd=6)
    a.head(4.55,pitch=-26,yaw=-12,roll=8); a.head(4.9,pitch=-22,yaw=-10)
    a.face(4.4,shut=.8,oh=.15); a.face(4.7,oh=.75,shut=.7); a.face(5.15,oh=.1,shut=.2)
    a.torso(5.05,pitch=4)
    # a last sour look where it went, a hand flung after it ("oh, come on"), two short shakes
    a.hand('R',5.12); a.hand('R',5.3,on='me',at=(.22,.10,.90),fingers=(.1,.6,-.8),palm=(-1,0,0),curl=.3,elbow=(.8,-.6,-.4))
    fling=dict(on='me',at=(.46,.20,1.26),fingers=(.8,.55,.2),palm=(-.2,.2,1),curl=.15,elbow=(.6,-.5,-.8))
    a.hand('R',5.52,**fling); a.hand('R',5.8,dz=-.015); a.hand('R',6.15,'rest',dx=.05)
    a.head(5.1); a.head(5.4,pitch=4,yaw=38,roll=-6); a.head(5.65,pitch=5,yaw=40); a.torso(5.55,yaw=8,pitch=3,roll=2)
    a.head(5.85,pitch=10,yaw=-10,roll=2); a.head(6.02,yaw=9); a.head(6.18,yaw=-6); a.head(6.45,pitch=0,yaw=0,roll=0)
    a.face(5.4,shut=.35,oh=0,smile=0); a.face(6.1,shut=0,smile=0); a.face(6.5,smile=.1)
    a.hand('L',6.45,'rest'); a.hand('R',6.45,'rest')
    a.hip(5.9); a.hip(6.45,x=0,z=-.01,roll=0,yaw=0); a.torso(6.45,pitch=0,yaw=0,roll=0); a.shoulders(6.45,up=0,fwd=0)
    return a
