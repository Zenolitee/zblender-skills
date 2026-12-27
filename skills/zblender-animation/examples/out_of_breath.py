"""He has just run all the way so as not to be late, pulls up, folds over with his hands on his knees and pants until he can stand again.
Beats: .0 comes in on two heavy steps / 1.2 pulls up, chin up, gulping air / 1.9 drops, hands on knees, head hangs /
2-4 pants, fast and big then slower (chest, shoulders, mouth) / 3.4 lifts his head: did he make it? / head drops again /
4.6 pushes off the knees, left hand on hip / 5.2 wipes forehead with the right / 6.2 head back, one long breath out, sags /
7.0 small shake of the head, arms fall, stands.
Weight: forward while running in; back and low while bent (hips behind the feet); right leg once up.
Leads: head first down and up; right hand reaches the knee before the left; chest then shoulders in each breath."""
from moves import *
NAME='out_of_breath'; LENGTH=7.8; CAST='m'
BEATS=[(0,'running in'),(1.3,'pulls up'),(2.15,'hands on knees'),(3.55,'looks up'),(4.3,'hangs again'),(5.45,'wipes brow'),(6.35,'long breath out'),(7.7,'stands')]
ENDS=(None,'stand')
CLOSE=[(2.15,'R'),(2.15,'L'),(3.55,'head'),(5.45,'head'),(6.35,'head')]

def build():
    a=Act()
    # still carrying the run: leaning in, elbows bent and pumping, two heavy braking steps
    a.hip(0,pitch=7); a.head(0,pitch=4)
    for s,o in (('R',1),('L',-1)):
        fwd=dict(on='me',at=(.17*o,.20,1.02),fingers=(-.2*o,.9,-.35),palm=(-1*o,0,0),curl=.7,elbow=(.6*o,-1,-.3))
        back=dict(on='me',at=(.22*o,-.05,.90),fingers=(0,.45,-.9),palm=(-1*o,0,0),curl=.7,elbow=(.5*o,-1,.2))
        for t,k in zip((0,.45,.85),(fwd,back,fwd) if o<0 else (back,fwd,back)): a.hand(s,t,**k)
    a.walk(.0,1.35,y=.85,stride=.43,arms=False)
    a.torso(.0,pitch=15); a.torso(.45,pitch=15); a.torso(.9,pitch=7)   # leaning into the run
    for t in (.24,.68): a.hip(t,z=.01)
    for t in (.46,.91): a.hip(t,z=-.055)
    a.hand('R',1.45,'rest',dx=.02); a.hand('L',1.55,'rest',dx=-.02)
    # pulls up: chin up, chest open, gulping
    a.head(.5,pitch=6); a.head(1.25,pitch=-18,roll=4)
    a.torso(1.3,pitch=-7); a.shoulders(.9); a.shoulders(1.3,up=18)
    a.face(.6,oh=.35); a.face(1.3,oh=.8,shut=.3)
    # down onto the knees, head first
    a.head(1.78,pitch=10,roll=0)
    a.hip(1.45,x=0,y=0,z=-.005,pitch=-2)
    a.hip(2.12,y=-.15,z=-.165,pitch=38,x=0,roll=0); a.hip(2.35,y=-.14,z=-.14,pitch=34)
    a.torso(2.18,pitch=27); a.shoulders(2.1,up=4,fwd=8)
    for s,t in (('R',0),('L',.12)):
        o=1 if s=='R' else -1
        a.hand(s,1.45+t,'rest')
        a.hand(s,1.75+t,on='me',at=(.19*o,.17,.74),fingers=(-.1*o,.6,-.8),palm=(-.6*o,-.5,-.5),curl=.3,elbow=(1*o,-.5,0))
        knee=dict(on='me',at=(.125*o,.15,.52),fingers=(-.3*o,.45,-.85),palm=(-.15*o,-.9,-.45),curl=.35,elbow=(1*o,-.1,-.1))
        a.hand(s,2.05+t,**knee); a.hand(s,4.35+t*1.5,**knee)
    # panting: the whole back heaves up and down over the braced arms, fast, then slower
    for t,p,k in ((2.3,.58,1.0),(2.88,.62,.95),(3.5,.7,.7),(4.2,.6,.6)):
        u=t+p*.42
        a.torso(u,pitch=27-15*k); a.torso(t+p,pitch=29)
        a.shoulders(u+.05,up=4+20*k,fwd=8-6*k); a.shoulders(t+p,up=2,fwd=10)
        a.face(u-.05,oh=.4+.55*k,shut=.5*k); a.face(t+p,oh=.15,shut=.1)
        a.hip(u,y=-.14+.012*k,z=-.14+.035*k,pitch=34-5*k); a.hip(t+p,y=-.145,z=-.15,pitch=35)
        if t<3: a.head(u+.08,pitch=12-14*k,roll=3*k); a.head(t+p+.05,pitch=17,roll=0)
    # did he make it? a look up and ahead, then it drops again
        a.head(3.55,pitch=-34,yaw=10,roll=6); a.head(3.95,pitch=-32,yaw=12,roll=6); a.head(4.35,pitch=14,yaw=0,roll=0)
    # pushes off: head, hips, then the trunk comes up last
    a.head(4.6,pitch=10); a.head(5.0,pitch=4)
    a.hip(4.45,y=-.14,z=-.165,pitch=36); a.hip(5.05,x=.035,y=.01,z=-.02,pitch=-2,roll=-4); a.hip(5.9,x=.035,y=0,z=-.015,roll=-4)
    a.torso(4.55,pitch=30); a.torso(5.2,pitch=-3,roll=2); a.shoulders(5.15,up=6,fwd=0)
    a.face(4.9,oh=.45,shut=0)
    # left hand to the hip, right wipes the brow
    a.hand('L',4.72,on='me',at=(-.17,.14,.62),fingers=(.1,.6,-.8),palm=(.6,-.5,-.5),curl=.3,elbow=(-.6,-.8,-.8))
    a.hand('L',4.98,on='me',at=(-.23,.08,.82),fingers=(.2,.6,-.75),palm=(1,0,0),curl=.3,elbow=(-1,-.6,-.9))
    a.hand('L',5.25,'hip'); a.hand('L',6.85,'hip')
    wipe=dict(on='head',fingers=(-.75,0,.66),palm=(-.3,-.6,-.8),curl=.25,elbow=(.9,.15,-.6))
    a.hand('R',4.8,on='me',at=(.20,.22,.85),fingers=(-.2,.8,-.3),palm=(-1,0,0),curl=.3,elbow=(.8,-.5,-.3))
    a.hand('R',5.3,at=(.12,.12,.085),**wipe); a.hand('R',5.7,at=(.01,.125,.095),**wipe)
    a.hand('R',5.95,on='me',at=(.27,.22,1.08),fingers=(.1,.8,-.4),palm=(-.5,0,-1),curl=.45,elbow=(.8,-.4,-.5))
    a.hand('R',6.4,'rest',dx=.03)
    a.head(5.3,pitch=14,yaw=8,roll=5); a.head(5.7,pitch=10,yaw=-8,roll=-4)
    # head back, one long breath out, everything sags
    a.shoulders(6.2,up=19); a.shoulders(6.75,up=0,fwd=7)
    a.torso(6.2,pitch=-10,roll=0); a.torso(6.8,pitch=8)
    a.head(6.15,pitch=-28,yaw=0,roll=0); a.head(6.45,pitch=-26); a.head(6.9,pitch=14)
    a.face(5.9,oh=.2,shut=0); a.face(6.2,oh=.1,shut=0); a.face(6.45,oh=.75,shut=0); a.face(7.0,oh=.1,shut=0,smile=.15)
    a.hip(6.2,y=.012,z=-.008,x=.02); a.hip(6.8,y=-.01,z=-.038,x=.025)
    # a small shake of the head at himself, arms fall
    a.head(7.1,pitch=10,yaw=13,roll=3); a.head(7.3,yaw=-10); a.head(7.5,yaw=3); a.head(7.75,pitch=0,yaw=0,roll=0)
    a.hand('L',7.45,'rest'); a.hand('R',7.3,'rest')
    a.hip(7.6,x=0,y=0,z=-.01,roll=0); a.torso(7.55,pitch=1,roll=0); a.shoulders(7.5,up=0,fwd=0); a.face(7.6,smile=.25)
    return a
