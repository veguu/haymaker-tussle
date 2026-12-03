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
def thunder():
    m=Mix(5.2)
    m.put(B(L("b_flap2")[int(.6*SR):int(1.25*SR)],lo=70,hi=2200),31,-17)                                  # up: one heavy flap of air
    m.put(T(B(L("bolt1"),lo=200,hi=7000),.35,.5),66,-11)                          # struck: the only sharp sound
    m.put(T(B(K(L("b_thud2"),.9),lo=35,hi=2600),.36,.3),91,-7,silent_before=88)    # down: the ground
    return m
def tidal():
    m=Mix(5.2)
    m.put(B(L("b_flap2")[int(.6*SR):int(1.25*SR)],lo=70,hi=2200),31,-18)         # up: one flap of air
    m.put(B(L("wave1"),lo=40,hi=7000),63,-6,silent_before=58)                     # the wave. Its own tail is the rain
    return m
def inkrise():
    m=Mix(5.2)
    m.put(B(K(L("leaf2"),.42),lo=120,hi=1800),36,-19,silent_before=14)            # the fist drags through the ink
    m.put(B(K(L("b_finish"),.95),hi=6000),49,-6)                                  # the punch
    m.put(T(B(K(L("wave2"),.72),lo=60,hi=1500),.7,.6),76,-15,silent_before=62)    # ink comes down
    return m
def dawn():
    m=Mix(5.2); h=B(K(L("glow1"),.5),lo=150,hi=1600)[:int(1.1*SR)]; h=h*np.linspace(0,1,len(h))**1.6; h[-900:]*=np.linspace(1,0,900)
    m.put(h,76,-17)                                                                 # gather: one low hum that swells and cuts out
    r=L("b_dragon1"); r=T(B(K(r,1.15),lo=90,hi=4200),.62,.35); r[:1500]*=np.linspace(0,1,1500)
    m.put(r*np.concatenate([np.linspace(1.5,1,int(.15*SR)),np.ones(len(r)-int(.15*SR))]),82,-9,start=True)     # the beam: one roar, as long as the beam
    return m
def claw():
    m=Mix(4.6); m.put(B(L("b_flap2"),lo=90,hi=2600),60,-21)                         # the turn: one soft flap
    c=B(L("b_claw1"),lo=70,hi=3800); m.put(c,75,-9,silent_before=66)                 # the swipe that ends in the hit
    m.put(T(B(L("b_blast1"),lo=50,hi=900),.28,.3),76,-14,silent_before=74); return m
if __name__=="__main__":
    n=sys.argv[1]; globals()[n]().save(n,.8)
