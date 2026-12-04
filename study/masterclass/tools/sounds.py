"""The sound of each skill (version 3, stereo): one sound per moment, quiet in between.  python tools/sounds.py <skill>
The owner, 2026-12-03: "a lot of them sound kinda low quality, like youd hear in an old anime ... not very crisp", with King Crimson's sound collection as the target and the fire hit as the best of mine.
Each hit = one body with the first instant of a bright designed sound on its front (crispmix.hit), chosen by tools/crisprank.py against that collection. No pitching, no muffling, no mono."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crispmix import Mix, load as L, fade as T, hit as H, top, band, finish
def at(m,x,frame,db): m.put(x,frame,db,at=top(x))                                        # the loudest instant lands on that frame
# Version 4. The owner on version 3: "idk why they are all so bassy and electric sounding, i just gave the jojo stuff as an example for crispness". So: natural sounds, chosen by
# what the thing IS and then by clarity (tools/clean.py), nothing electric, rumble under 75 Hz removed, nothing added.
# out in the open: recordings in one channel get a light outdoor tail (the Mushoku Tensei lightning spell the owner sent is wide, natural and rings on)
O=lambda x: finish(x,crack=0,sub=0,room=.13,tail=1.0,glue=0)
N=lambda name,a=0.,b=None,lo=75: O(band(L(name,a,b),lo=lo))
def cosmo():
    m=Mix(5); m.put(L("b_magic3"),24,-17); m.hush(63,108)                                  # a star gathers; gone when the fist closes
    at(m,N("ref/Sword_SFX_HitSound"),111,-5); at(m,N("GAMEMisc_Magic Creation 23",.2,2.45),124,-11); return m          # a clean punch, then the galaxy opens
def cross():
    m=Mix(5); at(m,N("b_wind1",lo=150),61,-16); m.hush(95,112); at(m,L("ref/Roblox_Fire_Fury_FireHit"),116,-6); return m  # the fire hit the owner likes best, untouched
def thunder():
    m=Mix(5); at(m,N("breeze1",lo=150),30,-20); at(m,T(band(L("STORM_Texas Rain Thunder Initial",53.13,54.37),lo=110),.4,.1),67,-12); m.hush(84,88)
    at(m,band(L("STORM_Texas Rain Thunder Initial",50.71,53.1),lo=60),91,-5); return m                  # real thunder, close
def tidal():
    m=Mix(5); at(m,N("breeze3",lo=150),46,-18); at(m,N("pse/splash_9119477742"),60,-6); return m
def inkrise():
    m=Mix(5); at(m,T(N("FOLYClth_ClothMovement29",0,1.33,lo=150),.4,.1),40,-18); m.hush(45,47); at(m,N("ref/Combat_Impact_Impact13"),49,-5); return m      # cloth, then the punch
def dawn_old():
    m=Mix(5); m.put(L("b_magic2"),14,-18); m.hush(77,81); at(m,T(N("ref/Roblox_Fire_Fury_FireBurst"),.95,.2),83,-7); return m      # light gathers, then it roars like a flame
def dawn():
    """generated, one style (the owner, 2026-12-03: "a sorta consistent style of sfx")"""
    m=Mix(5); m.put(L("st/gen_s_gather1"),12,-17); m.hush(76,80); at(m,L("st/gen_s_light1"),84,-6); return m
def claw():
    m=Mix(5); at(m,N("b_wind1",lo=200),62,-18); at(m,N("st/gen_claw1"),75,-5); return m
def mix():                                                                              # Bloom
    m=Mix(7); m.put(L("Button Arp Twinkle"),22,-20); m.put(L("leaf2"),98,-21); m.hush(150,180); m.put(L("b_magic3"),180,-8); m.put(L("Button Arp Twinkle"),280,-21); return m
if __name__=="__main__":
    n=sys.argv[1]; globals()[n]().save(n,dict(thunder=.62,tidal=.8,dawn=.8).get(n,.85))
