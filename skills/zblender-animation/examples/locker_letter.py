"""PLAN
Who and why: she opens her shoe locker for the hundredth time, finds a love letter, and is terrified somebody saw it before she has even read it.
Beats: eyes to her cubby (.3), left hand takes the knob (.9) and swings the door out past her (1.5), she freezes: a letter (2.1),
glances over her right shoulder, then left (2.7, 3.15), right hand darts in and takes it (3.75), draws it close while the left hand
shuts the door with a clap (4.45), hugs it to her chest, shoulders up, eyes shut, turned away (5.3), peeks at it and cannot stop
smiling (6.5), a small rise on the toes, lowers it and stands (7.9).
Weight: left while opening, forward over the right for the letter, back and to the right for the hug.
The cubby: .34 wide, floor at 1.04, top 1.32, knob at 1.16.
The door itself is not in ROOM (ROOM cannot move); the engine has to swing it: opens .95 to 1.5, shuts 4.1 to 4.45.
"""
from moves import *
NAME='locker_letter'; LENGTH=8.2; CAST='f'
BEATS=[(0,'stands'),(.95,'takes the knob'),(2.15,'a letter!'),(2.75,'anyone right?'),(3.2,'left?'),(3.75,'takes it'),(4.45,'shuts door'),(5.4,'hugs it'),(6.6,'peeks'),(7.95,'stands')]
CLOSE=[(.95,'L'),(2.15,'head'),(3.75,'R'),(5.4,'head'),(6.6,'head')]
CX,FY=-.14,.40                                                               # cubby middle, door face
def _p(n,x0,x1,z0,z1): return box(n,((x0+x1)/2,FY+.18,z0),(x1-x0,.36,z1-z0),(.85,.74,.55))
ROOM=[_p('lockers below',-.75,.50,0,1.024),_p('lockers above',-.75,.50,1.332,1.70),
      _p('cubby left wall',-.75,CX-.17,1.024,1.332),_p('cubby right wall',CX+.17,.50,1.024,1.332),
      box('shoes',(CX,.57,1.04),(.20,.22,.06),(.92,.92,.94))]
ROOM+=door(CX-.17,CX+.17,FY-.02,1.03,1.326,[(1.08,0),(1.5,95),(4.15,95),(4.45,0)])
TOUCH=[(.95,'L',(-.02,.385,1.163)),(3.75,'R',(-.07,.44,1.125)),(4.45,'L',(-.07,.39,1.17))]
HOLDS=[('R','letter',3.75,8.2)]
HITS=[4.45]

def build():
    a=Act()
    # eyes to the cubby, weight left, left hand to the knob
    a.head(.15); a.head(.4,pitch=8,yaw=-12); a.head(1.0,pitch=10,yaw=-10)
    a.hip(.3); a.hip(.9,x=-.03,y=.015,roll=3); a.torso(.35); a.torso(.95,pitch=6,yaw=-3,roll=-2)
    a.hand('L',.35); a.hand('L',.65,on='me',at=(-.15,.23,1.02),fingers=(.2,.9,.3),palm=(1,0,0),curl=.4,elbow=(-.8,-.4,-.5))
    a.hand('L',.95,on='floor',at=(-.045,.378,1.148),fingers=(.25,.95,0),palm=(1,0,0),curl=.7,elbow=(-.7,-.4,-.6)); a.hand('L',1.08)
    # door swings out on an arc, she leans back out of its way
    a.hand('L',1.3,at=(-.10,.23,1.165)); a.hand('L',1.55,at=(-.22,.15,1.165),fingers=(.45,.89,0))
    a.hip(1.35,x=-.01,y=-.035,roll=0); a.torso(1.35,pitch=0,yaw=-9,roll=0); a.head(1.45,pitch=6,yaw=-8)
    # sees it: head goes forward, a tiny flinch, then nothing moves
    a.head(1.95,pitch=13,yaw=-9,roll=0); a.head(2.12,pitch=2,yaw=-9,roll=5); a.head(2.45,pitch=3,yaw=-9,roll=6)
    a.hip(1.8,y=-.01,pitch=4); a.hip(2.12,y=-.07,z=-.004,pitch=-4); a.hip(2.45,y=-.07,z=-.004,pitch=-4)
    a.torso(1.85,pitch=9,yaw=-7); a.torso(2.12,pitch=-10,yaw=-6); a.torso(2.45,pitch=-8,yaw=-6)
    a.shoulders(1.9); a.shoulders(2.12,up=15,fwd=4); a.shoulders(2.45,up=13,fwd=4)
    a.face(1.9); a.face(2.12,oh=1,smile=.05); a.face(2.6,oh=.6)
    a.hand('R',1.75); a.hand('R',2.25,'mouth',dy=.02,dz=-.01); a.hand('R',2.5,'mouth',dy=.02,dz=-.01); a.hand('R',2.92,'chest',dy=.06,dx=.05,curl=.4)
    a.hand('L',2.6)
    # anybody looking? right shoulder, then left, eyes before shoulders
    a.head(2.75,pitch=0,yaw=55,roll=-4); a.head(2.95,pitch=0,yaw=58,roll=-4); a.head(3.2,pitch=2,yaw=-58,roll=4); a.head(3.34,pitch=2,yaw=-56,roll=4)
    a.torso(2.85,pitch=2,yaw=20); a.torso(3.02,pitch=2,yaw=20); a.torso(3.3,pitch=2,yaw=-20)
    a.hip(2.9,yaw=5,y=-.03,pitch=0); a.hip(3.35,yaw=-3)
    # snatches it: eyes, chest, hand, up and over the sill
    a.head(3.55,pitch=18,yaw=-6,roll=0); a.head(3.9,pitch=17,yaw=-6)
    a.hip(3.75,x=.01,y=.035,z=-.012,pitch=7,yaw=-4); a.hip(3.9,x=.01,y=.035,z=-.012,pitch=7,yaw=-4)
    a.torso(3.72,pitch=11,yaw=-13,roll=0); a.torso(3.9,pitch=11,yaw=-13)
    a.shoulders(3.4,up=10,fwd=4); a.shoulders(3.75,up=5,fwd=10)
    a.hand('R',3.22); a.hand('R',3.52,on='floor',at=(-.02,.30,1.15),fingers=(-.2,.97,0),palm=(-.5,0,-.87),curl=.25,elbow=(.8,-.4,-.5))
    a.hand('R',3.75,at=(-.045,.42,1.135),fingers=(-.15,.98,-.05),curl=.3); a.hand('R',3.86,at=(-.045,.42,1.14),curl=.55)
    a.fingers('R',3.55,.1,.1,.15,.2,.25); a.fingers('R',3.86,.6,.45,.55,.6,.65)
    a.hand('R',4.05,at=(-.01,.29,1.15),curl=.55)
    # close to her, and the other hand claps the door shut
    a.hand('R',4.4,on='me',at=(.09,.19,1.06),fingers=(-.8,.25,.5),palm=(0,-1,0),curl=.5,elbow=(.8,-.3,-.6))
    a.hand('L',3.95); a.hand('L',4.2,on='floor',at=(-.17,.23,1.17),fingers=(.4,.45,.8),palm=(.5,.85,-.2),curl=.25,elbow=(-.5,-.4,-.75))
    a.hand('L',4.45,at=(-.07,.385,1.17),fingers=(.45,0,.9),palm=(.25,.97,0),elbow=(-.5,-.35,-.8)); a.hand('L',4.6,at=(-.07,.385,1.17))
    a.head(4.2,pitch=12,yaw=4); a.head(4.45,pitch=8,yaw=-9)
    a.torso(4.2,pitch=4,yaw=-2); a.torso(4.45,pitch=9,yaw=3); a.hip(4.2,y=-.01,pitch=2); a.hip(4.45,y=.03,pitch=5,yaw=2)
    a.face(3.9,oh=.15,smile=.3); a.face(4.5,oh=0,smile=.5)
    # hugs it, turns away from the hall, shoulders to the ears, eyes shut
    a.hand('R',5.05,'chest',dy=.012,dz=.005,elbow=(.8,0,-.6)); a.hand('R',5.95,'chest',dy=.008,dz=.015)
    a.hand('L',4.93,on='me',at=(-.13,.27,1.06),fingers=(.35,.8,.5),palm=(1,0,.1),curl=.3,elbow=(-.7,-.4,-.6)); a.hand('L',5.38,'chest',dy=.035,dz=-.015,elbow=(-.8,0,-.6)); a.hand('L',5.95,'chest',dy=.03,dz=-.005)
    a.fingers('R',5.1,.3,.25,.3,.35,.4)
    a.hip(4.9,x=0,y=-.015,z=-.008,pitch=0,yaw=12,roll=0); a.hip(5.4,x=.035,y=-.04,z=-.03,pitch=-3,yaw=20,roll=-4); a.hip(5.95,x=.035,y=-.04,z=-.03,pitch=-3,yaw=21,roll=-4)
    a.torso(4.95,pitch=3,yaw=9,roll=2); a.torso(5.35,pitch=6,yaw=15,roll=8); a.torso(5.65,pitch=4,yaw=12,roll=4); a.torso(5.95,pitch=5,yaw=14,roll=7)
    a.head(5.0,pitch=14,yaw=10,roll=6); a.head(5.35,pitch=6,yaw=20,roll=18); a.head(5.95,pitch=4,yaw=18,roll=20)
    a.shoulders(4.9,up=4,fwd=8); a.shoulders(5.35,up=21,fwd=12); a.shoulders(5.95,up=19,fwd=12)
    a.face(5.0,smile=.7); a.face(5.3,smile=1,shut=1); a.face(5.95,smile=1,shut=1); a.face(6.2,smile=.7,shut=0)
    # a peek: holds it out a little, both hands, looks down at it
    a.shoulders(6.45,up=3,fwd=7); a.shoulders(7.0,up=4,fwd=7)
    a.hand('R',6.4,'read',dx=-.055,dy=.045,dz=.03); a.hand('R',7.0,'read',dx=-.055,dy=.045,dz=.035)
    a.hand('L',6.5,'read',dx=.09,dy=.07,dz=.02); a.hand('L',7.0,'read',dx=.09,dy=.07,dz=.025)
    a.head(6.35,pitch=27,yaw=8,roll=4); a.head(6.95,pitch=26,yaw=7,roll=9)
    a.torso(6.4,pitch=6,yaw=6,roll=0); a.torso(7.0,pitch=6,yaw=6,roll=1)
    a.hip(6.45,x=.01,y=-.02,z=-.012,pitch=0,yaw=9,roll=0); a.face(6.6,smile=1)
    # a happy rise on the toes, then down to her side and stands
    a.heel('LR',6.95,7.3,22); a.heel('LR',7.35,7.65,0)
    a.hip(7.3,z=.02,x=0,yaw=4); a.hip(7.75,z=-.025,y=0,yaw=0); a.hip(8.1,z=-.01)
    a.shoulders(7.3,up=13,fwd=5); a.shoulders(7.85,up=0,fwd=0)
    a.head(7.35,pitch=-6,yaw=0,roll=10); a.head(8.0,pitch=0,yaw=0,roll=0)
    a.torso(7.35,pitch=-3,yaw=2,roll=0); a.torso(7.9,pitch=1,yaw=0,roll=0)
    a.hand('L',7.15); a.hand('L',7.52,on='me',at=(-.17,.20,.98),fingers=(.15,.8,-.5),palm=(1,0,0),curl=.35,elbow=(-.3,-.9,-.5)); a.hand('L',7.9,'rest')
    a.hand('R',7.3,on='me',at=(.14,.22,1.0),fingers=(-.3,.7,.3),palm=(-.8,-.4,.3),curl=.5,elbow=(.7,-.6,-.4)); a.hand('R',7.95,'rest',curl=.55)
    a.face(8.2,smile=.7)
    return a
