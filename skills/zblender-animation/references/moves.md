# Every call

Seconds, metres, degrees. x right, y forward, z up, floor 0 - **the person's own right**. The figure is 1.5 m tall with hips at .91; the engine's retargeting scales the clip to other heights.
pitch + bows forward, yaw + turns right, roll + leans right. What you do not name stays as in the key before.

## The body
| Call | What | Useful sizes |
|---|---|---|
| `a.hip(t, x y z pitch yaw roll)` | where the pelvis is, from standing (z rests at -.01) | weight on the right leg `x=.035, roll=-4`; knees give `z=-.04`; bow `y=-.07, pitch=25` |
| `a.torso(t, pitch yaw roll)` | spine above the pelvis | relaxed 0 to 3, interested 8, laugh 20, stretch back -10 |
| `a.head(t, pitch yaw roll)` | from the shoulders | look at own hands `pitch=22`; someone beside `yaw=45`; curious `roll=10` |
| `a.shoulders(t, up= fwd=)` or `upL upR fwdL fwdR` | 0 to 25 | shrug `up=16`; shy `fwd=10`; the shoulder of a raised arm goes up by itself |
| `a.face(t, shut= smile= oh=)` | 0 to 1 | blinks come by themselves; surprise `oh=.6` |
| `a.hold(t)` / `a.hold(t,'torso','L')` | everything / these stay as they are until t. Parts: hip torso head sho face L R | |

Moves with several keys flow through them; two equal keys stand still. `a.drift = 0` switches the small living movement off (default 1).

## The hands
`a.hand('R', t, 'chin')`, or `'LR'` for both, mirrored (put the leading hand's key about .1 s earlier with separate calls).
Places: `rest hip front behind pocket belly chest fist elbow mouth chin cheek ear eyes nape up wave phone read reach offer lap desk side`. `side` is a point out past the hip, on the way behind the back or into a pocket.
- Shift one: `dx= dy= dz=` (metres; with 'LR', dx mirrors). Example: a wave is `a.hand('R',.5,'wave')`, then `dx=-.05` and `dx=.05` in turn every .16 s. `dx` counts from the named place when you name one, else from the last key.
- Build your own: `on=` what it follows, `at=(x,y,z)` where the **palm** is, `fingers=(x,y,z)` which way they point, `palm=(x,y,z)` which way it faces, `curl=` 0 flat to 1 fist, `elbow=(x,y,z)` which way the elbow points.
  `on`: `'me'` (the floor point between the feet, turning with the person: z is height above the floor), `'floor'` (the room, does not move along: use it for furniture), `'hips' 'spine' 'chest' 'head'` (from that joint, moving with it). For two people `'Yhips' 'Yspine' 'Ychest' 'Yhead' 'YL' 'YR'` are the other one's.
  A hand on a wall in front: `on='floor', at=(.12,.42,1.15), fingers=(0,.15,1), palm=(0,1,0), curl=.1, elbow=(.7,-.3,-.7)`.
  A finger on a button in front: `fingers=(0,1,.1), palm=(-.3,0,-1)` and `a.fingers('R', t, thumb=.6, index=0, middle=.95, ring=1, little=1, fold=1)`. The fingertip is .10 in front of the palm.
- **Something rests on the hand, or the hand rests on something:** then the hand is placed in the room (`on='floor'`) and the body comes to it. Chin on the hand at a desk: `on='floor', at=(.08,-.145,.91), fingers=(-.25,-.25,.93), palm=(-.85,-.45,.1), curl=.4, elbow=(.25,.45,-1)` with `torso` pitch 15, `head` pitch -9 roll 11, `desk(y=-.01)`; see `examples/class_bored.py`.
- `.work/anims/<NAME>/where.txt` lists after every run where head joint, shoulders and palms are at each beat, in room metres. Read it instead of guessing.
- Hands that turn over wrongly make the wrist snap. Proven: push a door shut, left `fingers=(.45,0,.9), palm=(.25,.97,0), elbow=(-.5,-.35,-.8)`, coming from `fingers=(.4,.45,.8), palm=(.5,.85,-.2)`; hug something flat, `'chest'` for both with the left one `dy=.03` and .3 s later. Mirror x for the other side. Between two very different palms put a key half way.
- A hand on `'head'` is flung along when the head turns fast: take it to `'chest'` before the look, or turn the head slower. `dx` of a single hand is plain room direction, + is the person's right.
- **Handing something over** at T: both hands meet there (`TOUCH` for `'R'` and `'BR'`), `HOLDS=[('R','letter',0,T),('BR','letter',T,99)]`; stand .75 apart, the giver's trunk bends 20 or more so the arms get long, and both hold it for .3 s before one lets go: `examples/give_letter.py`.
- Reach: the palm gets at most about .50 from the shoulder (shoulder height 1.17, .13 to the side). Further away needs `torso` pitch or yaw, or a step.
- `a.fingers('R', t, thumb= index= middle= ring= little= fold=)` 0 straight to 1.2 closed; give keys at the beginning and the end too (relaxed is .3). Once used it replaces `curl` of that hand for the whole clip.

## Feet and getting about
- `Act(stance=dict(dx=.075, dy=0, dyaw=7))`: half the distance between the feet, toes out. Narrow and shy: dx=.055, dyaw=1.
- `a.step('R', t0, t1, dx= dy= dyaw=, lift=.05)`: put a foot down elsewhere beside the body. Move the hips over the other foot first.
- `a.heel('R', t0, t1, 30)` rises on the ball of the foot, `-14` taps the toes, `0` puts it back.
- `a.walk(t0, t1, y=2.0)`: from standing to standing, with arms; about .5 s a step of .55 m; 2.2 m and more needs .6 s per half metre, else the feet slide. `arms=False` when the hands do something else.
- `a.turn(t0, t1, 180)`: on the spot, eyes first. The number is the direction to face afterwards, + is right.
- `a.pant(t0, t1, every=.6, size=1)`: heavy breathing on top of the pose he has at t0, slowing down; see `examples/out_of_breath.py` for hands on the knees.
- `a.stamp('R', t0, t1)`: knee up and hard down at t1 (allow .4 s); weight over the other foot first, `HITS=[t1]`; see `examples/missed_bus.py`.
- `a.root(t, x= y= yaw=)`: moves the body point alone (weight in a big lunge); feet stay where they are.
- `a.sit(t0, t1, back=.36, seat=.42)` and `a.rise(t0, t1)`: trunk and hips; you do the hands and any look back. `a.seated()` begins on the chair. Then `ENDS`.
These write hip, torso and head keys during their time. Add your own before and after, not in the middle.

## At the top of the recipe
| | |
|---|---|
| `CAST='f'` | figure: `f`, `m`; two people `'fm'` |
| `ROOM = chair() + desk()` | only for the pictures and checks: `chair(y=-.36, seat=.42)`, `desk(y=.21, top=.70)`, `machine(y=.62)` (front face at y), `locker(y=.55)`, `wall(y=-.2)`, `door(x0, x1, y, z0, z1, keys=[(.95,0),(1.5,95),(4.1,95),(4.45,0)], hinge='left')` which swings (room door, locker door; the hand has to follow the edge on its arc, `examples/locker_letter.py`), `[box('counter',(x,y,0),(w,d,h))]`; use the real measures of the project's prop when it has one. Tall things in front are left out of the FRONT and CLOSE pictures and shown in SIDE |
| `HOLDS = [('R','phone',.6,3.0)]` | something in the hand from .6 to 3.0 s, for the pictures: phone cup can bottle book pen bag letter coin shoes. Round things lie across the palm: `curl=.6`, palm sideways `(-1,0,0)` for the right hand keeps a can upright when the fingers point forward. |
| `TOUCH = [(1.2,'R',(.05,.62,1.10))]` | the fingertip or palm must be at this point of the room then; a miss prints where the finger really is |
| `ENDS = ('stand','stand')` | must begin and end relaxed so that it blends with the engine's idle; `None` for sitting or holding: `('stand',None)` |
| `LOOP = (.8, 4.4)` | the engine repeats this part; pose at both times must be the same. `(0, LENGTH)` for an idle (then `ENDS=(None,None)` if it does not begin relaxed) |
| `STYLE = 'cartoon'` or `dict(preset='calm', size=.8)` | overrides `.work/style.json` for this clip (presets and knobs: SKILL.md) |
| `INSTALL = 'Assets/Animations'` | folder `--install` copies the FBX to, from the project's folder |
| `HITS = [1.2]` | a real impact at this moment, so a jerk is wanted |
| `JUMPS=True`, `LEANS=True` | leaves the floor on purpose; leans on something, so balance is not checked |

## Two people
`build()` returns `(a, b)`: `Act(y=-.27)` and `Act(y=.27, yaw=180)` stand face to face at talking distance; `CAST='ff'`, `ENDS` holds for both. `CLOSE` and `TOUCH` take `'BR'` for the other one's right hand. Hands that hold the other use `on='Ychest'` and so on, so that they stay there when the other moves. Whoever is touched reacts .1 to .2 s later, never at the same moment.
