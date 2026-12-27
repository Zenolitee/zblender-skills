"""Walk three metres, stop, turn round."""
from moves import *
NAME='walk_stop_turn'; LENGTH=5.6; CAST='f'
BEATS=[(0,'stands'),(.5,'sets off'),(1.0,'stride'),(1.5,'stride'),(2.0,'stride'),(2.9,'stops'),(3.4,'settled'),(3.9,'head turns'),(4.3,'feet follow'),(5.2,'faces back')]
def build():
    a=Act(); a.walk(.2,3.0,y=3.0); a.turn(3.6,4.8,180); a.hand('L',3.9,'rest',dx=-.015); a.hand('LR',5.2,'rest'); return a
