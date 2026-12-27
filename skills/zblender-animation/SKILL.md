---
name: zblender-animation
description: Make a new character animation, or rebuild and polish an existing one, for any game or 3D project with headless Blender - gestures, idles, sitting down, standing up, turning, stopping, walking up to things, using a phone, a door, a machine, eating, waving, reacting, two people together. Delivered as a baked humanoid clip with film strips, a video and measured checks for sliding feet, broken wrists, pops and stiff timing. Use this whenever someone asks to animate, make a move, gesture, pose, idle, reaction or interaction for a person, or says an animation looks stiff, robotic, clunky, floaty or fake, even if they only name the action ("she should lean on the counter", "make him check his watch") and never say Blender. Not for props that only spin or open, and not for faces, hair or clothes.
---

# Blender animation

`<skill>` below is the folder of this file (`~/.claude/skills/zblender-animation`). Run the command **from the project's folder**: recipes go in `.work/anims/recipes/`, results in `.work/anims/<NAME>/`. Needs Blender (set `BLENDER` to its path if it is not found), Python with Pillow, and ffmpeg for the video.

You write one short recipe: who does what with which part at which second. One command bakes it on a human figure, films it, draws film strips and measures it. The command catches technical faults: joints that cannot bend that way, sliding feet, hands inside the body, jerks. **Only you can see whether a person with a reason is moving there**, so the quality comes from the plan before the recipe and from how honestly you judge the strips.

The usual failure is a move with no fault that still looks like a robot: every part starts and stops at the same moment, both arms mirror each other, the trunk stays a plank while the hands work, and nothing happens before or after the main action. The bar is a clip somebody would guess the meaning of with the sound off, from across the street.

## 0. Fit the project, once

Before the first clip, look at the project the clips are for: which engine, what genre, who the characters are, the camera distance, and the animations it already has (open or film a few). Then write `.work/style.json` in the project's folder and tell the user what you chose and why in a sentence. No project to look at: ask, or stay on `natural`.

```json
{"preset": "cartoon", "size": 1.3}
```

| preset | motion | suits |
|---|---|---|
| `natural` (default) | as the recipe says | life sims, stories, slice of life |
| `calm` | smaller, smoother | realistic, adventure, horror, anything seen close up |
| `cartoon` | bigger poses, holds and then moves | stylised, comedy, seen from far |
| `snappy` | quick off the mark, sharp stops | action, arcade, menus and reaction barks |

The knobs, each overriding the preset: `size` (how far trunk, head and shoulders go; 1 is as written), `smooth` (how much their moves are rounded off; 1, more is softer), `snap` (1 to 1.6: a move waits, then goes faster). A recipe's `STYLE = 'calm'` or `STYLE = dict(size=1.2)` overrides the file for that clip.

Styles act on trunk, head and shoulders (and the face's timing). Hands, hips and feet keep the recipe's places and times, so contacts, steps and loops stay true. They are a tuning of the same acting, not another animator: for a much bigger cartoon, also make the hand poses and holds in the recipe bigger. Recipes (and `examples/`) are tuned at `natural`; in another style the checks can report a jerk, a hand in the body or a raised elbow, mostly where hands follow the chest or head. Fix that clip (move the key, or give it a smaller `STYLE`); do not ignore it. Change the style, not every recipe, when the clips look foreign beside the project's own.

## 1. Look first

- **Refurbishing:** find the old clip in the project and watch it. Search the code for its name: how long may it be, does it loop (then keep the loop), what must it still mean? List what looks fake in it; that list is your job. (The sheet cannot film other people's FBX files. From the second pass on, its top row BEFORE is your previous pass.)
- **New:** stand up in your mind and do it. What moves first? Where does the weight go? What do the eyes do before the hand does anything? Which hand would you really use, and what does the other one do meanwhile?

## 2. Plan on paper, before any code

Write this at the top of the recipe as a comment. It decides the result.

1. **Who and why, in one sentence:** "She is sure the machine ate her coin and pats it as if it were a dog." A reason gives you the head, the shoulders and the timing; "presses a button" gives you nothing.
2. **Beats:** 4 to 9 moments with times, in order: the look, the wind-up (a small move the other way), the move, the overshoot, the settle, the hold, the afterthought, back to standing. A hold needs .4 s or more to be read. The afterthought (a second look, a small nod, brushing the hands off) is what makes it a person.
3. **Weight:** on which leg, when does it change? The hips move before the hand on anything bigger than a finger.
4. **Who leads:** eyes and head .1 to .3 s ahead of the hands; one hand ahead of the other. Never two parts on one key time for the whole clip.
5. **Contacts:** what is touched, at what height and when. Put the furniture in ROOM and the point in TOUCH.
6. **Size:** a player sees it from 2 to 4 metres. Trunk 5 to 25 degrees, head 8 to 35, hips 2 to 6 cm. Below that it does not exist; much above it becomes a cartoon.

Times that feel right: a glance .15 to .25 s, a hand to the face .35 to .5 s, a bow down .5 s, sitting down 1.0 to 1.3 s, a turn round .9 to 1.2 s, a step .45 to .55 s. Gestures last 2 to 5 s in all, a longer job at most 8, and a player waiting for their drink would like it shorter: cut beats, not holds. A fast move next to a long hold beats two medium ones.

## 3. Write the recipe

`.work/anims/recipes/<name>.py`. Read `<skill>/references/moves.md` now: every call, every named hand place, furniture, looping, two people. Then read the one file in `<skill>/examples/` that is nearest to your job; its poses are proven, take numbers from it:

| example | shows |
|---|---|
| `idle_sporty` | a man bouncing on his feet, arm stretch, looking out, boxing, a hop; loops |
| `idle_shy` | standing idle that loops, small hands, hair tuck |
| `called_behind`, `walk_stop_turn` | walking, stopping, looking back, turning, waving |
| `vending_buy` | working at a machine, squatting, things in the hand |
| `give_letter` | two people, an object changes hands, shy bow |
| `high_five` | two people, contact, wind-up and bounce |
| `out_of_breath` | a man, bent over, hands on knees, wiping the brow |
| `locker_letter` | a door that swings, taking something out, surprise, looking round, hugging |
| `missed_bus` | calling after something, sagging, stamping, huffing: anger |
| `phone_funny` | phone out of the pocket, reading, laughing, putting it away |
| `class_bored`, `sit_and_rise` | on a chair, at a desk, leaning on the hand, sitting down and up |

```python
"""the plan from step 2"""
from moves import *
NAME = 'check_watch'; LENGTH = 3.4          # seconds
BEATS = [(0,'stands'),(.35,'looks down'),(.7,'wrist is up'),(1.6,'startled'),(3.2,'stands')]   # the plan's beats: they choose the pictures
CLOSE = [(.9,'L'),(1.7,'head')]             # up to five close pictures: (second, 'L' 'R' or 'head')

def build():
    a = Act()                               # stands relaxed, arms down, facing forward
    a.head(.1); a.head(.35, pitch=20, yaw=-14)                    # eyes first
    a.hand('L', .2); a.hand('L', .7, 'chest', dy=.08); ...         # then the arm
    return a
```

**A call with only a time keeps everything as it is until then.** That is how a move gets a beginning: without `a.hand('L', .2)` the hand would start drifting at 0. The same makes holds: `a.hold(1.6)` freezes all parts, `a.hold(1.6,'L','torso')` some. Breathing, a slow drift and blinking are added for you.

## 4. Run it

```bash
python <skill>/scripts/anim.py .work/anims/recipes/<name>.py </dev/null
```

10 to 30 seconds. It prints `ok`, `FIX` and `NOTE` lines and writes `sheet.jpg`, `beats.jpg` and `<NAME>.mp4`. The pictures come from the baked clip, posed on the two figures in `dolls/` (made in VRoid Studio, see `CREDITS.md`), not on the project's own characters.

## 5. Judge it

Beats are held poses and hide bad timing. For every hit, step, turn and hand coming down, also look between them, 24 pictures of a 1 to 4 second stretch (S = start, L = length, F = 24/L):

```bash
ffmpeg -y -loglevel error -ss S -t L -i <NAME>.mp4 -vf "fps=F,scale=-1:330,tile=8x3" -frames:v 1 strip.jpg </dev/null
```

Open `sheet.jpg` with the Read tool, then `beats.jpg`, every time. Answer in writing, naming what you see and not what you meant:

1. **Cover the title.** What is this person doing and feeling? If you would say "moving an arm", the pose is too small or has no reason.
2. **Is each key pose a clear outline?** FRONT is filmed from the person's front left: aim big arm moves a little to their right, or they end as a dot. A hand in front of the trunk, seen from the front, disappears: move it out to the side or turn the body. Check SIDE too.
3. **Do the trunk, hips and head act,** or are they a stand for the arms? Compare the first and the third picture: only the arm different means the body is missing.
4. **Is there a wind-up and a settle?** In the speed curves a good move is a hill with a small one before or after it. One lonely symmetrical hill per move is a robot. Colours that rise and fall at exactly the same time are a robot too.
5. **Are there holds?** Hills without flat parts between them read as fidgeting; one long flat part reads as switched off.
6. **Fastest stretch:** do hands travel in arcs round the body, or straight through it? Does any arm look broken, any elbow stick up, any finger go through something?
7. **Where do the eyes look?** The head must face what the hands do, or have a reason not to.
8. **Close pictures:** do hands touch what they should, and lie on it rather than hover or sink in?

Write down **every** weak point of the whole clip first, then fix them all in one edit and run once. Changing one number per run is what makes this slow. Expect two to four passes; at the fifth, stop polishing numbers and ask which beat to cut or simplify. If a FIX or a pose resists after two tries, change the pose, not the numbers: a real person would pick an easier one.

**Last test:** write your STILL WEAK list first. If it says a part is stiff, a beat cannot be read or something passes through something, that is the next thing to fix and not something to report. The work is delivered once and nobody else will fix it.

## 6. Hand over

Leave the result in `.work/anims/<NAME>/`. The deliverable is `out/<NAME>.fbx` (with two people also `out/<NAME>_other.fbx`): a baked clip, 30 pictures a second, on an armature with VRM-style bone names (`J_Bip_*`), no mesh. Run with `--install` only if you were told to put it into the project; it copies the FBX to the recipe's `INSTALL` folder and refuses while a check fails.

- **Unity:** select the FBX, Rig tab, Animation Type Humanoid, Create From This Model, Apply; check the bone mapping under Configure. Any Humanoid character can then play it.
- **Godot, Unreal, others:** import the FBX and use the engine's retargeting (Godot: a BoneMap with a humanoid profile; Unreal: IK Rig and IK Retargeter). Same skeleton names can use it directly.
- **Not in the file:** the face (blink, smile, mouth), furniture and held things. They are only in the pictures; do them in the engine.
- **Not tested:** this version has not been imported into any engine. Say so to the user and check the first clip on their character (arm and finger rotations, root motion, scale) before making many.

```
NAME: what it is, how long, looping or not
SHEET: path of the last sheet.jpg and the mp4, and how many passes
NUMBERS: any FIX or NOTE line left and why
STILL WEAK: what you would improve next, honestly
SKILL GAPS: anything this skill or its helpers got wrong, left out or made slow
```

## What usually goes wrong

| You see | Because | Do |
|---|---|---|
| A robot | all parts share the same key times | head .1 to .2 s earlier, the second hand .1 s later, the torso between them |
| A shop dummy with one live arm | only `hand` keys | give `hip`, `torso`, `shoulders` and `head` a key at every beat; raise the shoulder of an arm that works |
| Floaty | long even moves, no holds | shorten the move, lengthen the hold, add a wind-up of 2 to 5 degrees the other way |
| Drifts before it starts | no key at the moment it should begin | `a.hand('R', t)` with only the time |
| Twitchy | many small keys close together | fewer beats; one clear thing at a time |
| Wrist bent or arm twisted | fingers and palm chosen without thinking of the forearm | start from a named place in HANDS and change `at` a little; fingers point roughly on from the elbow |
| Hand goes through the chest or thigh | the straight line between two places does | a key half way with `on='me'` further out in front or to the side |
| A hand pressed to the cheek or ear with a thing in it fails | the arm is too short with the elbow in | bring the head to the hand: `roll` 12 to 18 towards it, `yaw` a little away |
| The stop after a walk does not read | nothing happens to the momentum | `walk` rocks over the toes by itself; leave .4 s free after its end before the next key of hip and torso |
| A laugh or a surprise stays small | only the face and a hand do it | faces are small at 3 m: let the trunk do it. Laugh: `torso` pitch 5 back, then 22 forward, shoulders up 8 and 19 in turn every .2 s, head to one side so the face stays visible; `face(smile=1, shut=1, oh=.5)` |
| A slap, clap or press lands softly | the hand slows into the contact | a key .10 s before with the hand still 15 to 20 cm away, the contact held .04 s, and 10 cm back .10 s after |
| A punch looks limp or droops | aimed sideways, trunk turned away | straight ahead at shoulder height, `fingers` along the forearm, the striking shoulder forward (`torso` yaw 16 to 24), the other fist at the chin |
| An elbow swings out as a hand drops from the face | straight from 'mouth' or 'read' to 'rest' | one key between: `on='me',at=(.17,.20,.98)`, `elbow=(.3,-.9,-.5)` (left: x negative) |
| Giving looks like showing | they stand too close, elbows bent | .9 m apart, trunk 18 to 23 forward |
| Falls over | the hips stay in the middle while a foot lifts or the trunk leans | move the hips over the standing foot (`x` 3 to 6 cm) or back when bending forward |
| Loop shows a jump | first and last pose differ | `LOOP=(a,b)` and the same keys at a and b |
