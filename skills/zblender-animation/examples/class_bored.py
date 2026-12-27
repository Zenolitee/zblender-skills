"""Who and why: a student in a dull lesson props her chin on her right hand, loses the fight with sleep, slips off it,
jerks awake, checks whether anyone saw, rubs an eye and settles back to endure the rest.
Beats: propped and bored / lids heavy / first nod, catches it / sinks again, further / slips off, jerks up (hit) /
checks left and right / rubs eye / stifles a yawn and settles back on the hand. Loops seated.
Weight: on the right elbow; after the jolt it goes back onto the seat. Head leads, hands follow. Contacts: chin on right hand, left forearm on desk."""
from moves import *
NAME='class_bored'; LENGTH=8.0; CAST='f'
BEATS=[(0,'chin on hand'),(1.2,'lids heavy'),(2.0,'first nod'),(2.45,'catches it'),(3.55,'sinks'),(3.95,'jolts awake'),(4.55,'who saw?'),(5.75,'rubs eye'),(6.6,'stifles a yawn'),(8.0,'propped again')]
ROOM=chair(y=-.36,seat=.42)+desk(y=-.01,top=.70)
CLOSE=[(.3,'head'),(3.55,'head'),(3.95,'head'),(5.75,'head'),(.3,'L')]
LOOP=(0,8.0); ENDS=(None,None); HITS=[3.75]

def propped(a,t):
    a.hip(t,pitch=6); a.torso(t,pitch=15,yaw=-3,roll=4); a.head(t,pitch=-9,yaw=-6,roll=11); a.shoulders(t,upL=0,upR=7,fwdL=6,fwdR=8)

def build():
    a=Act(stance=dict(dx=.08,dyaw=5)); a.seated()
    def prop(t,dy=0,dz=0): a.hand('R',t,on='floor',at=(.082,-.145+dy,.91+dz),fingers=(-.25,-.25,.93),palm=(-.85,-.45,.1),curl=.4,elbow=(.25,.45,-1))
    left=dict(where='desk',at=(-.01,.045,.725),fingers=(.72,.7,-.05),elbow=(-.8,.1,-.6))   # left forearm across the desk
    propped(a,0); prop(0); a.hand('L',0,**left); a.face(0,shut=.25,smile=0)
    a.hold(.5); a.head(1.1,pitch=-10,yaw=12,roll=12); a.face(.5,shut=.25); a.face(1.2,shut=.55)     # gaze drifts off, lids drop
    # one lazy tap of the left fingers
    for t,v in ((.5,.2),(.72,.0),(.9,.55),(1.15,.2)): a.fingers('L',t,thumb=.2,index=v,middle=v*.8,ring=v*.5,little=v*.4)
    a.head(1.45,pitch=-3,yaw=2,roll=12); a.torso(1.4,pitch=15,yaw=-3,roll=4); a.hand('R',1.4)
    # first nod
    a.head(2.05,pitch=17,roll=14); a.torso(2.15,pitch=19,roll=5); prop(1.8,.012,-.032); prop(2.1,.016,-.042); a.face(2.0,shut=.95)
    a.head(2.4,pitch=-12,roll=8); a.torso(2.55,pitch=14,roll=3); prop(2.55); a.face(2.45,shut=.35)
    # sinks again, further, and stays down
    a.head(2.75,pitch=-5,roll=10); a.face(3.0,shut=1); a.torso(2.75,pitch=15,roll=4); prop(2.8,.006,-.016); a.hip(2.8,pitch=6)
    a.head(3.45,pitch=19,roll=20); a.torso(3.5,pitch=23,roll=8); prop(3.45,.028,-.062); a.hip(3.5,pitch=9)
    # slips off the hand: head drops past it, hand falls aside
    a.head(3.68,pitch=30,yaw=-20,roll=-14); a.torso(3.7,pitch=26,yaw=-9,roll=-10); a.hand('R',3.68,'desk',at=(.23,-.02,.84),curl=.5); a.face(3.65,shut=1,oh=0)
    # jolt
    a.head(3.92,pitch=-15,yaw=0,roll=-3); a.torso(4.0,pitch=-7,yaw=0,roll=-1); a.hip(3.98,pitch=-5); a.shoulders(3.95,up=18,fwd=0)
    a.face(3.88,shut=0,oh=.45); a.hand('R',3.95,'desk',at=(.19,-.055,.735),curl=.05); a.hand('L',3.68); a.hand('L',3.95,dz=.03,dx=.02); a.hand('L',4.2,dz=-.03,dx=-.02)
    # did anyone see?
    a.head(4.15,pitch=-6,yaw=0,roll=0); a.head(4.5,pitch=0,yaw=-38,roll=-3); a.torso(4.55,pitch=2,yaw=-8); a.head(4.8,yaw=-36)
    a.head(5.15,pitch=2,yaw=24,roll=2); a.torso(5.2,pitch=4,yaw=4,roll=0); a.shoulders(4.7,up=4,fwd=3); a.face(4.6,shut=0,oh=0); a.hip(4.6,pitch=0)
    # rubs an eye
    a.hand('R',4.75,'desk'); a.head(5.5,pitch=14,yaw=0,roll=9); a.torso(5.6,pitch=10,yaw=-3,roll=2)
    a.hand('R',5.5,'eyes'); a.face(5.45,shut=.8)
    for i,t in enumerate((5.65,5.8,5.95,6.1)): a.hand('R',t,'eyes',dx=.012 if i%2 else -.008,dz=-.008 if i%2 else .008)
    # sigh: chest fills, then everything lets go, back onto the hand
    a.torso(6.55,pitch=5,yaw=-2,roll=1); a.head(6.55,pitch=-6,yaw=5,roll=2); a.shoulders(6.55,up=14,fwd=2); a.face(6.3,shut=.7,oh=.8); a.hip(6.55,pitch=1)
    a.hand('R',6.45,'mouth'); prop(7.1); a.face(7.0,shut=.45,oh=0)
    propped(a,7.6); a.head(7.6,pitch=-7); propped(a,8.0); prop(8.0); a.hand('L',8.0,**left); a.face(8.0,shut=.25,oh=0)
    a.fingers('L',8.0,thumb=.3,index=.3,middle=.33,ring=.35,little=.38)
    return a
