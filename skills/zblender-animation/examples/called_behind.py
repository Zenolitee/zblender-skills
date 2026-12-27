"""A student walking to class hears her name behind her: she is not sure it was meant for her, checks over her
right shoulder, sees who it is and only then brings the whole body round, pleased.
Beats: stands .0 / sets off .3 / walks, eyes a little down / call at 1.5: head lifts / last step closes, weight
settles back 2.3 / head then chest look over the right shoulder 2.4-2.8 / hold "me?" / feet come round 3.2-4.3
(eyes lead) / sees them: brows up, smile, head tilt, small bob 4.6 / small wave 4.9-5.5 /
hand down, weight onto one leg, waits 6.2.
Weight: walking; back on both as she stops; left leg while looking back; right leg while waiting.
Leads: eyes and head, then chest, then hips and feet; arms hang and come after."""
from moves import *
NAME='called_behind'; LENGTH=6.4; CAST='f'
CLOSE=[(1.75,'head'),(2.9,'head'),(4.4,'head'),(4.85,'head'),(5.2,'R')]
BEATS=[(0,'stands'),(.8,'walking'),(1.65,'hears it'),(2.3,'stops'),(2.85,'over shoulder'),(3.55,'comes round'),(3.95,'feet follow'),(4.4,'sees them'),(4.8,'yes?'),(5.2,'waves'),(6.2,'waits')]

def build():
    a=Act()
    a.head(.1); a.head(.45,pitch=9)                                   # walks looking a little down
    a.walk(.05,2.45,y=1.45)
    a.head(1.5,pitch=9); a.head(1.75,pitch=-9,yaw=8)                  # the call: chin up, ear first
    a.face(1.55); a.face(1.75,oh=.3); a.face(2.6,oh=.15)
    # stopped: the momentum rocks her forward and back, arms swing on, then the look over the shoulder
    a.head(2.75,yaw=68,pitch=3,roll=-5); a.head(3.15,yaw=72,pitch=1,roll=-8)
    a.torso(2.34,pitch=7); a.torso(2.55,pitch=-4,yaw=4); a.torso(2.82,pitch=-2,yaw=33,roll=5); a.torso(3.1,pitch=-2,yaw=40,roll=5)
    a.hip(2.38,z=-.038,y=.035); a.hip(2.6,z=-.012,y=-.012); a.hip(2.9,x=-.038,roll=4,yaw=12,z=-.014,y=0); a.hip(3.15,x=-.038,roll=4,yaw=13,z=-.014)
    a.shoulders(2.4); a.shoulders(2.9,upR=13,fwdR=-6,fwdL=10)
    a.hand('L',2.6); a.hand('L',3.0,'rest',dy=.11,dx=-.02)   # arms trail the twisting chest
    a.hand('R',2.7); a.hand('R',3.1,'rest',dy=-.09,dx=.05)
    a.turn(3.2,4.3,180)
    a.shoulders(3.7,up=2,fwd=0)
    # sees who it is
    a.face(4.0,oh=.1); a.face(4.35,oh=.35,smile=.3); a.face(4.8,smile=.8,oh=0); a.face(LENGTH,smile=.6)
    a.head(4.45,pitch=-6,yaw=0,roll=0); a.head(4.75,pitch=10,roll=13); a.head(5.15,pitch=0,roll=10); a.head(5.9,pitch=1,roll=5)
    a.shoulders(4.45); a.shoulders(4.7,up=13); a.shoulders(5.1,up=2)
    a.torso(4.7,pitch=8,yaw=0); a.torso(5.15,pitch=1); a.torso(5.9,pitch=2,roll=2)
    a.hip(4.5,x=0,z=-.01); a.hip(5.2,x=.035,roll=-5,z=-.018); a.hip(LENGTH,x=.035,roll=-5)
    a.hand('L',4.45,'rest'); a.hand('R',4.4)                            # a small wave at shoulder height
    a.hand('R',4.85,'wave',dy=.02,dz=-.17,fingers=(-.2,.15,1)); a.hand('R',5.03,dx=.07,fingers=(.42,.05,1)); a.hand('R',5.22,dx=-.075,fingers=(-.3,.12,1)); a.hand('R',5.42,dx=.06,fingers=(.3,.05,1)); a.hand('R',5.62,dx=-.03,dz=-.03,fingers=(-.1,.3,1),curl=.25)
    a.hand('R',6.15,'rest',dx=.02); a.hand('L',LENGTH,'rest')
    return a
