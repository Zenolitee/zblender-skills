"""Sit down on a chair, settle, get up again."""
from moves import *
NAME='sit_and_rise'; LENGTH=5.0; CAST='f'
BEATS=[(0,'stands'),(.3,'bends'),(.75,'hips go back'),(1.2,'lands'),(1.6,'settled'),(3.1,'chest forward'),(3.4,'pushes up'),(4.2,'stands')]
ROOM=chair(y=-.36,seat=.42)
CLOSE=[(1.8,'R'),(1.8,'head')]
def build():
    a=Act(stance=dict(dx=.08,dyaw=5))
    a.sit(.2,1.3); a.hand('LR',.2); a.hand('LR',.7,'lap',dz=.14,dy=-.02); a.hand('LR',1.35,'lap')
    a.hold(2.8); a.rise(2.9,4.1); a.hand('LR',3.4,'lap',dz=.08); a.hand('LR',4.3,'rest')
    return a
