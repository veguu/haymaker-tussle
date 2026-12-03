"""The sound of each skill: one sound per event, each its own kind, quiet in between.  python tools/sounds.py <skill>
The b_* takes are from the project's own bank (sfx-lab); out/sfx/bank.txt says what each is made of."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Mix, SR
L,B,K,T=Mix.load,Mix.band,Mix.pitch,Mix.tail
def cosmo():
    m=Mix(5.2)
    m.put(B(K(L("b_magic3"),.62),lo=300,hi=4200),34,-21)                       # a star gathers: the only shimmer
    m.put(B(T(L("b_ice2"),.07,.06),lo=250,hi=3600),62,-15)                      # crushed: one dry crunch, then nothing
    m.put(B(K(L("b_finish"),.85),hi=6000),111,-6)   # the punch
    m.put(T(B(K(L("b_blast3"),.8),lo=45,hi=1600),.9,1.0),122,-12,silent_before=115)           # the galaxy rolls away
    return m
def cross():
    m=Mix(5.2)
    m.put(B(L("b_suck3")[int(1.5*SR):int(1.95*SR)],lo=180,hi=5000),61,-14)                        # through them: one whip of air. Then nothing for most of a second
    m.put(T(B(L("b_pop1"),lo=300,hi=4500),.05,.05),105,-17)                      # the fist closes
    m.put(T(B(K(L("b_fire2"),.9),lo=40,hi=3200),1.1,.8),121,-9,silent_before=114)   # the X
    return m
if __name__=="__main__":
    n=sys.argv[1]; globals()[n]().save(n,.8)
