"""A thirsty woman treats herself to a drink: she has been thinking about it all afternoon, and hugs the cold can close.
Beats: looks at the machine and the slot, fishes a coin out of the right pocket (weight left), leans and feeds the slot (waist height, right of her),
eyes run over the rows, finger hovers and dips back (cannot decide), presses (little bounce on the toes), waits, clunk: head drops first,
squats to the flap, left hand on the knee, takes the can, rises, hugs it under her chin with both hands, shoulders up, lowers it and stands.
Weight: left while digging, right towards the slot, centre for the choice, hips back and down for the flap.
The machine's buttons are .44 m in front of her."""
from moves import *
NAME='vending_buy'; LENGTH=9.2; CAST='f'
BEATS=[(0,'stands'),(.95,'digs for a coin'),(1.95,'coin in'),(2.75,'cannot decide'),(3.65,'presses'),(4.45,'waits'),(5.65,'takes can'),(7.35,'hugs the cold can'),(8.9,'stands')]
CLOSE=[(1.95,'R'),(3.65,'R'),(5.65,'R'),(7.35,'head')]
MX=-.15                                                                      # middle of the machine
def _p(n,x,w,y0,y1,z0,z1,c): return box(n,(MX+x,(y0+y1)/2,z0),(w,y1-y0,z1-z0),c)
ROOM=[_p('cabinet',0,1.05,.56,1.15,0,1.85,(.20,.36,.62)),_p('window',0,.97,.47,.56,.86,1.72,(.80,.86,.90)),
      _p('flap',-.077,.58,.525,.56,.28,.44,(.10,.14,.22)),_p('sill',-.077,.61,.47,.56,.205,.232,(.6,.62,.65)),
      _p('pay',.312,.33,.515,.56,.52,.84,(.08,.11,.22)),_p('slot',.40,.02,.50,.515,.745,.80,(.8,.8,.82)),
      _p('button',.206,.07,.442,.47,1.146,1.168,(.9,.9,.92))]
TOUCH=[(1.95,'R',(.25,.49,.775)),(3.65,'R',(.06,.44,1.157))]
HOLDS=[('R','coin',1.25,1.97),('R','can',5.65,9.2)]
POINT=dict(thumb=.6,index=0,middle=.95,ring=1,little=1,fold=1)

def build():
    a=Act()
    # eyes to the machine, then down to the pocket
    a.head(.1); a.head(.35,pitch=4,yaw=5); a.head(.75,pitch=18,yaw=24,roll=3); a.head(1.15,pitch=20,yaw=20)
    a.hip(.2); a.hip(.75,x=-.03,roll=3); a.hip(1.2,x=-.03,roll=3)
    a.torso(.3); a.torso(.85,pitch=4,yaw=12,roll=-3); a.torso(1.2,pitch=4,yaw=10,roll=-3)
    a.shoulders(.3); a.shoulders(.8,upR=10); a.shoulders(1.2,upR=7)
    a.fingers('R',.9,.5,.5,.6,.7,.7)
    a.hand('R',.35); a.hand('R',.8,'pocket'); a.hand('R',1.0,dz=-.025,curl=.6); a.hand('R',1.2,'pocket',curl=.8)
    a.hand('L',.45); a.hand('L',1.0,'rest',dx=-.03,dy=.02)
    # coin to the slot: eyes, hips, hand
    a.head(1.5,pitch=27,yaw=17,roll=0); a.head(2.15,pitch=28,yaw=16)
    a.hip(1.4,x=0,roll=0); a.hip(1.9,x=.035,y=.0,z=-.075,pitch=11,roll=-2,yaw=-4); a.hip(2.15,x=.035,y=.0,z=-.075,pitch=11,roll=-2,yaw=-4)
    a.torso(1.85,pitch=19,yaw=2,roll=2); a.torso(2.15,pitch=19,yaw=2,roll=2)
    a.shoulders(1.85,upR=4,fwdR=10)
    a.fingers('R',1.5,.5,.3,.7,.85,.9); a.fingers('R',1.95,.3,0,.6,.8,.9)
    a.hand('R',1.5,on='me',at=(.25,.20,.90),fingers=(0,.95,-.2),palm=(-1,0,0),curl=.5,elbow=(.7,-.7,-.3))
    a.hand('R',1.83,on='floor',at=(.25,.44,.73),fingers=(0,1,-.1),palm=(-1,0,0),elbow=(.7,-.6,-.4))
    a.hand('R',1.95,at=(.25,.49,.69)); a.hand('R',2.12,at=(.25,.49,.685))
    # straighten, choose: eyes along the rows, finger hovers, pulls back
    a.head(2.4,pitch=-6,yaw=-20,roll=-7); a.head(2.75,pitch=-8,yaw=-22,roll=-9); a.head(3.05,pitch=-2,yaw=12,roll=8); a.head(3.3,pitch=8,yaw=5,roll=2); a.head(3.95,pitch=8,yaw=5)
    a.hip(2.6,x=-.02,y=0,z=-.008,pitch=0,roll=2,yaw=0); a.hip(3.15,x=0,y=.01,roll=0); a.hip(3.35,y=-.012); a.hip(3.62,x=-.05,y=.0,z=0,pitch=3,roll=2); a.hip(3.9)
    a.torso(2.6,pitch=-3,yaw=-5,roll=-3); a.torso(3.1,pitch=2,yaw=2,roll=2); a.torso(3.35,pitch=0); a.torso(3.62,pitch=5,yaw=-8,roll=0); a.torso(3.92,pitch=5)
    a.shoulders(2.6,up=0,fwd=0); a.shoulders(3.65,upR=8,fwdR=8)
    a.fingers('R',2.5,**POINT); a.fingers('R',3.9,**POINT)
    a.hand('R',2.6,on='me',at=(.15,.21,1.05),fingers=(-.15,.7,.7),palm=(-1,0,0),curl=.6,elbow=(.7,-.3,-.7))
    a.hand('R',2.95,on='floor',at=(.20,.29,1.18),fingers=(-.1,1,.1),palm=(-.3,0,-1),elbow=(.7,-.3,-.7))
    a.hand('R',3.25,at=(.11,.24,1.12))
    a.hand('R',3.4,at=(.07,.22,1.13))
    a.hand('R',3.65,at=(.06,.435,1.150),fingers=(0,1,.07)); a.hand('R',3.86,at=(.06,.430,1.149)); a.hand('R',4.0,at=(.10,.27,1.13))
    a.hand('L',2.3); a.hand('L',2.85,'chin'); a.hand('L',3.5,'chin')
    # a happy bounce on the toes, hands together, then wait for it
    a.heel('LR',3.92,4.12,16); a.heel('LR',4.2,4.4,0)
    a.hip(4.12,x=0,y=-.02,z=.012,pitch=0,roll=0); a.hip(4.38,y=-.03,z=-.03)
    a.torso(4.1,pitch=-3,yaw=0); a.shoulders(4.05,up=14); a.shoulders(4.45,up=2,fwd=0)
    a.hand('R',4.24,'fist'); a.hand('L',4.28,'fist',dy=-.02)
    a.hand('R',4.6,'fist',dz=-.04); a.hand('L',4.72,'fist',dy=-.02,dz=-.05)
    a.fingers('R',4.15,.6,.9,.95,1,1,fold=1); a.face(3.7); a.face(4.05,smile=.8,shut=.0)
    a.head(4.2,pitch=-4,yaw=0,roll=8); a.head(4.55,pitch=0,roll=8)
    # clunk: head first, then down she goes
    a.head(4.8,pitch=30,yaw=-4,roll=0); a.head(5.4,pitch=14,yaw=-6); a.head(5.75,pitch=16,yaw=-6)
    a.hip(4.7,y=-.03,z=-.012,pitch=-2)
    a.hip(5.45,x=-.01,y=-.17,z=-.37,pitch=24,yaw=-8); a.hip(5.65,x=-.01,y=-.16,z=-.385,pitch=26,yaw=-8); a.hip(5.9,y=-.17,z=-.375,pitch=24)
    a.torso(4.85,pitch=6); a.torso(5.5,pitch=28,yaw=-8); a.torso(5.7,pitch=31,yaw=-10); a.torso(5.95,pitch=27)
    a.step('R',4.72,4.98,dy=-.13,dx=.10,lift=.03); a.heel('R',5.0,5.45,30); a.heel('L',5.0,5.45,6)
    a.hand('L',4.8); a.hand('L',5.4,on='me',at=(-.13,.10,.60),fingers=(.25,.8,-.55),palm=(0,-.4,-1),curl=.3,elbow=(-1,-.2,.1))
    a.hand('R',4.75); a.hand('R',5.15,on='me',at=(.13,.25,.75),fingers=(0,.75,-.65),palm=(-1,0,0),curl=.2,elbow=(.8,-.6,0))
    a.hand('R',5.52,on='floor',at=(.02,.40,.34),fingers=(0,.95,-.3),palm=(-1,0,0),curl=.15,elbow=(.9,-.3,.1))
    a.hand('R',5.68,at=(.02,.41,.32),curl=.7); a.hand('R',5.85,at=(.02,.41,.33))
    a.fingers('R',5.4,.1,.1,.1,.1,.15); a.fingers('R',5.7,.4,.6,.65,.7,.75)
    # up with it: hips first, the can follows close to the body
    a.hand('R',6.25,on='me',at=(.15,.22,.66),fingers=(-.2,.9,.2),palm=(-1,0,0),curl=.7,elbow=(.8,-.6,-.1))
    a.hand('L',6.0); a.hand('L',6.7,'rest',dx=-.02,dy=.06)
    a.heel('LR',6.0,6.5,0); a.step('R',6.9,7.15,lift=.03)
    a.hip(6.45,x=0,y=-.05,z=-.07,pitch=11,yaw=0); a.hip(6.85,y=0,z=0,pitch=-2)
    a.torso(6.4,pitch=10,yaw=0); a.torso(6.9,pitch=-3)
    a.head(6.3,pitch=16,yaw=8); a.head(6.8,pitch=10,yaw=16)
    # hugs the cold can under her chin with both hands
    a.hand('R',6.85,on='me',at=(.13,.23,.98),fingers=(-.45,.65,.6),palm=(-1,0,0),curl=.7,elbow=(.7,-.5,-.6))
    a.hand('R',7.3,on='me',at=(.065,.19,1.14),fingers=(-.45,.3,.85),palm=(-1,-.2,0),curl=.7,elbow=(.7,-.4,-.7))
    a.hand('R',7.95,on='me',at=(.07,.19,1.145))
    a.hand('L',6.85); a.hand('L',7.4,on='me',at=(-.045,.18,1.10),fingers=(.7,.3,.65),palm=(.5,-.2,.85),curl=.45,elbow=(-.7,-.4,-.7))
    a.hand('L',7.95,on='me',at=(-.043,.18,1.105))
    a.head(7.3,pitch=6,yaw=10,roll=12); a.head(7.62,pitch=1,yaw=6,roll=7); a.head(7.95,pitch=4,yaw=9,roll=11)
    a.face(6.9,smile=.8); a.face(7.3,smile=1,shut=1); a.face(7.95,smile=1,shut=1); a.face(8.25,smile=.7,shut=0)
    a.shoulders(6.9,up=0); a.shoulders(7.35,up=16,fwd=6); a.shoulders(7.95,up=15,fwd=6); a.shoulders(8.5,up=0,fwd=0)
    a.hip(7.4,x=-.025,z=-.02,roll=3); a.hip(8.0,x=-.028,z=-.02,roll=3); a.hip(8.8,x=0,z=-.01,roll=0)
    a.torso(7.45,pitch=-4,yaw=8,roll=4); a.torso(8.0,pitch=-3,yaw=9,roll=4); a.torso(8.8,pitch=0,yaw=0,roll=0)
    # down to the side, a look at it
    a.hand('R',8.45,on='me',at=(.17,.20,.96),fingers=(-.15,.85,-.2),palm=(-1,0,0),curl=.7,elbow=(.6,-.7,-.4))
    a.hand('R',9.0,'rest',curl=.7); a.hand('L',8.2); a.hand('L',8.85,'rest')
    a.fingers('R',9.2,.4,.6,.65,.7,.75)
    a.head(8.4,pitch=18,yaw=14,roll=4); a.head(8.95,pitch=0,yaw=0,roll=0)
    return a
