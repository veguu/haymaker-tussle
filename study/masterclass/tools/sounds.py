"""The sound of each skill: one sound per event, each its own kind, quiet in between.  python tools/sounds.py <skill>
The b_* takes are from the project's own bank (sfx-lab); out/sfx/bank.txt says what each is made of."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Mix, SR
L,B,K,T=Mix.load,Mix.band,Mix.pitch,Mix.tail
# Version 2 (2026-12-03). The owner: "the sfx choice for all of them is quite bad". The ear (tools/pick.py) heard why: pitched down and muffled, every sound had become
# the same "fire explosion" or "deep boom". Now each moment uses one sound that is recognised as what it is, as recorded: no pitching, no muffling, only a trim.
# pse/ = Roblox's own licensed library ("Pro Sound Effects"): the number is the asset id, free in any Roblox game. ref/ = sounds inside the owner's downloads. gen_ = ElevenLabs
SOFT=lambda x,k=.35: x-k*B(x,lo=2200,hi=9000)                                            # take the edge off without muffling it
def cosmo():
    m=Mix(5); s=L("b_magic3"); m.put(T(s,1.0,.08),40,-18)                              # a star gathers. It is cut off when the fist closes
    m.x[int(63/60*SR):]=0; m.put(L("ref/Combat_Impact_Impact12"),111,-7)              # the punch, out of the quiet
    m.put(L("pse/boom_9125484367"),120,-11,silent_before=116); return m                # the galaxy opens
def cross():
    m=Mix(5); m.put(L("ref/Roblox_Fire_Fury_Wind"),61,-14)                            # through them. Then nothing for most of a second
    m.put(L("ref/Roblox_Fire_Fury_FireHit"),116,-7,silent_before=112); return m        # the burning X
def thunder():
    m=Mix(5); m.put(L("pse/slash_9126013644"),28,-19)                                  # up
    m.put(SOFT(T(L("pse/zap_9120985853"),.32,.18),.5),66,-13,start=True)               # struck: electricity on the fist
    m.put(L("pse/thunder_9126068434"),90,-6,start=True,silent_before=88); return m     # down: the lightning itself
def tidal():
    m=Mix(5); m.put(L("ref/Roblox_Fire_Fury_sledgehammer_swing"),46,-18)              # the turn
    m.put(L("pse/splash_9119477742"),59,-6,start=True,silent_before=57); return m      # the wave
def inkrise():
    m=Mix(5); m.put(T(L("ref/Combat_Impact_Impact13"),.3,.15),48,-7,start=True)       # the uppercut
    m.put(L("pse/splat_9120589933"),74,-11,silent_before=66); return m                 # the ink comes down
def dawn():
    m=Mix(5); m.put(SOFT(L("gen_charge1")),74,-17); m.x[int(77/60*SR):]=0              # power gathers, and stops
    m.put(SOFT(T(L("gen_beam2"),.8,.35),.45),82,-8,start=True); return m               # the beam, as long as the beam
def claw():
    m=Mix(5); m.put(L("ref/Roblox_Fire_Fury_SFX_Axe_Swing_03"),61,-17); m.put(SOFT(L("gen_claw1"),.2),75,-7,silent_before=70); return m
def mix():                                                                              # Bloom (its film reads out/sfx/mix.wav): a chime, petals, the bloom, the chime again
    m=Mix(7); m.put(L("lib_twinkle"),25,-20); m.put(SOFT(L("leaf2")),104,-20); m.put(L("b_magic3"),181,-8,start=True); m.put(L("lib_twinkle"),283,-21); return m
if __name__=="__main__":
    n=sys.argv[1]; globals()[n]().save(n,dict(cross=.62,thunder=.62,tidal=.75,inkrise=.62,dawn=.6).get(n,.8))
