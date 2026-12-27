"""PLAN
Who and why: she has carried a letter to her friend all day and, if she does not push it into her hands this second, she never will.
Her friend has no idea what it is, then does, and takes it as something that matters.
Beats: A stands with it at her side, B waits (0) - A looks down at it, brings it in front, both hands (1.0) - peeks up, ducks (1.6)
- draws it in to her chest, a breath (2.0) - thrusts it out with a bow, eyes shut (2.5) - B blinks at it, then at her (2.8)
- B's hand takes it (3.4) - A's empty hands spring back to her mouth, B looks at the letter (4.1)
- B smiles up and nods, A peeks, hugs her own hands, eyes shut, up on her toes (5.3) - both settle (6.4).
Weight: A sways onto the left leg while she hesitates, forward onto the toes for the offer, back after it.
B stays back in surprise, then comes forward to take it.
Who leads: A's eyes before her hands; B's head before her hand; A lets go a beat after B has it.
Distance .80 m; the letter changes hands in the middle at 1.02 m.
"""
from moves import *
NAME='give_letter'; LENGTH=6.6; CAST='ff'
D=.47; T=3.4                                  # half the distance, moment the letter changes hands
AT=(.059,D-.06,1.00); BT=(.0,D-.06,1.04)      # right palms then, each from her own feet: A under the letter, B over it
BEATS=[(0,'stand'),(1.05,'both hands'),(1.6,'peeks'),(2.05,'breath'),(2.55,'here!'),(2.9,'for me?'),(3.4,'takes it'),(4.15,'oh!'),(5.3,'so happy'),(6.6,'stand')]
CLOSE=[(1.6,'head'),(T,'R'),(4.15,'head'),(4.3,'BR'),(5.3,'head')]
TOUCH=[(T,'R',(AT[0],AT[1]-D,AT[2])),(T,'BR',(-BT[0],D-BT[1],BT[2]))]
HOLDS=[('R','letter',0,T),('BR','letter',T,99)]

UNDER=dict(on='me',curl=.15)
def pair(a,t,y,z,dy=0):
    """A holds it in both hands, palms up, the left one a little behind"""
    a.hand('R',t,at=(.059,y,z),fingers=(-.45,.9,0),palm=(-.3,0,.95),elbow=(.6,-.5,-.75),**UNDER)
    a.hand('L',t,at=(-.045,y+dy,z-.015),fingers=(.45,.9,.05),palm=(.55,-.1,.83),elbow=(-.5,-.5,-.75),**UNDER)

def build():
    a=Act(y=-D,stance=dict(dx=.055,dyaw=-1)); b=Act(y=D,yaw=180)
    # ---- A: the shy one ----
    a.head(.2); a.head(.55,pitch=22,yaw=8,roll=4); a.head(1.1,pitch=24,yaw=0,roll=5)
    a.face(.5,smile=.05)
    a.hand('R',.35); a.hand('R',.72,on='me',at=(.17,.17,.90),fingers=(-.2,.7,-.6),palm=(-.8,0,.6),curl=.25,elbow=(.8,-.6,-.4))
    a.hand('L',.55); a.hand('L',.9,on='me',at=(-.09,.17,.92),fingers=(.35,.8,-.2),palm=(.5,0,.85),curl=.2,elbow=(-.8,-.5,-.5))
    pair(a,1.15,.19,.95)
    a.shoulders(.4); a.shoulders(1.15,up=6,fwd=11)
    a.hip(.45); a.hip(1.3,x=-.035,z=-.016,roll=4.5); a.torso(.5); a.torso(1.3,pitch=5,yaw=-4,roll=-2)
    # peeks up through her lashes, then loses her nerve
    a.head(1.35); a.head(1.6,pitch=-9,yaw=2,roll=10); a.head(1.82,pitch=25,yaw=-7,roll=6)
    a.face(1.6,oh=.2,smile=.15)
    # wind-up: in to the chest, a breath
    pair(a,1.7,.19,.95); pair(a,2.08,.12,1.08)
    a.shoulders(2.08,up=17,fwd=8); a.torso(1.7); a.torso(2.08,pitch=-8,yaw=0,roll=0)
    a.hip(1.75); a.hip(2.1,x=0,y=-.028,z=-.02,roll=0,pitch=-2)
    a.head(2.1,pitch=12,yaw=0,roll=2)
    a.face(2.05,shut=1,smile=0,oh=0)
    # out with it: hips, then bow and arms together, a little past the place
    a.hip(2.48,y=.022,z=-.018,pitch=9); a.hip(2.75,y=.015,pitch=7)
    a.torso(2.52,pitch=23); a.torso(2.78,pitch=18); a.torso(3.35,pitch=19)
    a.heel('LR',2.2,2.48,9)
    pair(a,2.46,D-.03,1.02); pair(a,2.68,AT[1],AT[2])
    a.head(2.5,pitch=27,yaw=0,roll=3); a.head(3.05,pitch=22,yaw=2,roll=4)
    a.shoulders(2.5,up=15,fwd=18); a.shoulders(3.3,up=14,fwd=15)
    # feels her take it: opens her eyes, the hands wait a beat, then fly home
    a.face(3.3,shut=1); a.face(3.52,shut=0,oh=.45)
    pair(a,T,AT[1],AT[2]); pair(a,3.55,AT[1],AT[2]-.012)
    a.head(3.4); a.head(3.62,pitch=4,yaw=0,roll=4)
    a.hand('R',3.98,'mouth',dx=-.004,dy=.016,dz=-.035,curl=.45); a.hand('L',4.1,'chest',dx=.0,dy=.045,dz=-.02,curl=.45,fingers=(.85,.1,.3))
    a.torso(3.6,pitch=14); a.torso(4.05,pitch=-2,yaw=6,roll=2); a.hip(3.65); a.hip(4.1,x=.03,y=-.035,z=-.012,pitch=0,yaw=5,roll=-3.5)
    a.heel('LR',3.6,3.95,0)
    a.shoulders(4.0,up=18,fwd=10)
    # cannot look: turns her face away, then peeks back
    a.head(4.2,pitch=18,yaw=28,roll=10); a.head(4.55,pitch=19,yaw=30,roll=11); a.face(4.2,shut=.6,oh=.1,smile=.3)
    a.head(4.95,pitch=4,yaw=8,roll=12); a.face(4.95,smile=.8,shut=0,oh=0); a.face(5.3,smile=1,shut=1); a.face(5.75,smile=1,shut=1); a.face(6.0,shut=0)
    # her friend smiles: both hands drop together in front, a happy rise on the toes, settles
    a.hand('R',4.45); a.hand('R',5.1,'chest',dx=.005,dy=.045,curl=.6); a.hand('L',4.55); a.hand('L',5.25,'chest',dx=-.005,dy=.055,dz=-.03,curl=.6,fingers=(.85,.1,.3))
    a.heel('LR',4.95,5.3,20); a.heel('LR',5.55,5.95,0)
    a.hand('R',5.7,'chest',dx=.005,dy=.045,curl=.6); a.hand('L',5.75,'chest',dx=-.005,dy=.055,dz=-.03,curl=.6)
    a.shoulders(5.3,up=17,fwd=10); a.shoulders(5.75,up=15,fwd=10); a.torso(4.55); a.torso(5.1,pitch=4,yaw=-3,roll=-2); a.hip(5.15,x=-.03,y=-.015,yaw=-2,roll=3.5)
    a.head(5.35,pitch=-3,yaw=3,roll=17); a.head(5.9,pitch=12,yaw=0,roll=8)
    a.hand('R',6.05,'rest',dx=.05,dy=.09,dz=.08); a.hand('L',6.15,'rest',dx=-.06,dy=.1,dz=.09); a.hand('R',6.4,'rest'); a.hand('L',6.5,'rest')
    a.shoulders(6.3,up=0,fwd=0); a.torso(6.3,pitch=0,yaw=0,roll=0); a.hip(6.3,x=0,y=0,z=-.01,pitch=0,yaw=0,roll=0); a.head(6.35,pitch=0,yaw=0,roll=0)
    a.face(6.4,smile=.6)
    # ---- B: the friend ----
    b.head(.15); b.head(.5,pitch=-3,yaw=-30,roll=-2); b.head(.85,pitch=-3,yaw=-32,roll=-2); b.head(1.25,pitch=6,yaw=3,roll=9); b.head(1.9,pitch=4,yaw=2,roll=11)
    b.hip(.9); b.hip(1.5,x=.025,roll=-3); b.torso(1.0); b.torso(1.6,pitch=7,yaw=4,roll=3)
    b.face(1.0,smile=.4)
    # it comes at her: back a little, eyes on the letter, on her friend, on the letter
    b.head(2.35); b.head(2.6,pitch=19,yaw=2,roll=3); b.head(2.9,pitch=20,yaw=2,roll=3); b.head(3.08,pitch=-2,yaw=0,roll=-7)
    b.torso(2.3); b.torso(2.62,pitch=-7,yaw=0,roll=0); b.torso(2.9,pitch=-6)
    b.hip(2.3); b.hip(2.65,x=.01,y=-.03,z=-.012,roll=-1,pitch=-2)
    b.shoulders(2.35); b.shoulders(2.62,up=13); b.face(2.35); b.face(2.6,oh=.8,smile=.15); b.face(3.1,oh=.35,smile=.4)
    b.hand('L',2.3); b.hand('L',2.75,'chest',dx=-.02,dy=.035,curl=.4)
    # takes it
    over=dict(on='me',fingers=(-.45,.9,0),palm=(0,0,-1),elbow=(.8,-.4,-.6))
    b.hand('R',2.75); b.hand('R',3.1,at=(.07,.24,1.13),curl=.05,**dict(over,fingers=(-.3,.95,-.1),palm=(-.3,0,-1)))
    b.hand('R',T,at=BT,curl=.25,**over); b.hand('R',3.58,at=(BT[0],BT[1]-.01,BT[2]),curl=.3,**over)
    b.fingers('R',3.1,.05,.05,.08,.1,.12); b.fingers('R',3.55,.5,.3,.35,.4,.45)
    b.head(3.3,pitch=18,yaw=4,roll=0); b.torso(3.38,pitch=9,yaw=-6); b.hip(3.35,x=-.01,y=.035,z=-.016,pitch=5,roll=1); b.shoulders(3.35,up=4,fwd=8)
    # draws it in and turns it up to see
    read=dict(on='me',fingers=(-.9,.35,.2),palm=(-.5,-.65,.55),curl=.3,elbow=(.8,-.4,-.7))
    b.hand('R',3.85,on='me',at=(.09,.27,1.06),fingers=(-.75,.65,.05),palm=(-.5,-.2,-.3),curl=.3,elbow=(.8,-.4,-.7))
    b.hand('R',4.2,at=(.085,.22,1.07),**read)
    b.hand('L',3.65); b.hand('L',4.3,at=(-.095,.215,1.045),**dict(read,fingers=(.8,.5,.25),palm=(.45,-.65,.6),elbow=(-.8,-.4,-.7)))
    b.hip(4.1,x=0,y=-.012,pitch=0,roll=0); b.torso(4.15,pitch=4,yaw=0,roll=0); b.head(4.1,pitch=25,yaw=-2,roll=-3); b.head(4.5,pitch=25,yaw=2,roll=-5)
    b.face(3.9,oh=.6,smile=.3); b.face(4.5,oh=0,smile=.6)
    # looks up, warm, a nod
    b.head(4.85,pitch=-3,yaw=0,roll=9); b.head(5.1,pitch=13,yaw=0,roll=8); b.head(5.4,pitch=1,yaw=0,roll=8)
    b.face(4.9,smile=1); b.torso(4.85,pitch=1,yaw=2,roll=2); b.hip(4.9,x=.025,roll=-3); b.shoulders(4.9,up=2,fwd=4)
    b.face(5.2,shut=1); b.face(5.55,shut=0)
    # keeps it: lowers it to her side and stands
    b.hand('L',4.9); b.hand('L',5.45,on='me',at=(-.17,.20,.95),fingers=(.1,.75,-.6),palm=(1,0,0),curl=.35,elbow=(-.3,-.9,-.4)); b.hand('L',6.0,'rest')
    b.hand('R',5.45); b.hand('R',5.95,on='me',at=(.18,.17,.93),fingers=(-.15,.7,-.65),palm=(-.95,0,-.2),curl=.35,elbow=(.7,-.7,-.3)); b.hand('R',6.4,'rest')
    b.shoulders(6.2,up=0,fwd=0); b.torso(6.1,pitch=0,yaw=0,roll=0); b.hip(6.2,x=0,y=0,z=-.01,pitch=0,roll=0); b.head(6.1,pitch=0,yaw=0,roll=0)
    b.face(6.4,smile=.6)
    return a,b
