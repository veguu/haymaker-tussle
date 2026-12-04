"""The sound of each skill (version 3, stereo): one sound per moment, quiet in between.  python tools/sounds.py <skill>
The owner, 2026-12-03: "a lot of them sound kinda low quality, like youd hear in an old anime ... not very crisp", with King Crimson's sound collection as the target and the fire hit as the best of mine.
Each hit = one body with the first instant of a bright designed sound on its front (crispmix.hit), chosen by tools/crisprank.py against that collection. No pitching, no muffling, no mono."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crispmix import Mix, load as L, fade as T, hit as H, top, band
def at(m,x,frame,db): m.put(x,frame,db,at=top(x))                                        # the loudest instant lands on that frame
def cosmo():
    m=Mix(5); m.put(L("b_magic3"),24,-17); m.hush(63,108)                                  # a star gathers; cut dead when the fist closes
    at(m,T(H("st/gen_jpunch1","punch",.45),.5,.06),111,-5); at(m,H("st/gen_galaxy2","slice",.6),121,-9); return m
def cross():
    m=Mix(5); at(m,T(L("DSGNStngr_Action Deploy Units Sword",.1,1.2),.5,.1),61,-14); m.hush(90,112)
    x=L("ref/Roblox_Fire_Fury_FireHit"); at(m,x,116,-6); return m                          # the one the owner likes best: untouched
def thunder():
    m=Mix(5); at(m,T(L("WINDDsgn_Wind, Rush, Whoosh",0,1.),.35,.1),30,-19)
    at(m,T(H("st/gen_zap2","punch",.45),.34,.08),67,-9); m.hush(84,89); at(m,H("st/gen_thunder1","punch",.8,bass=1.3),91,-5); return m
def tidal():
    m=Mix(5); at(m,T(L("WINDDsgn_Wind, Rush, Whoosh",0,1.),.5,.1),46,-17); m.hush(56,58); at(m,H("st/gen_jwave3","punch",.8),60,-6); return m
def inkrise():
    m=Mix(5); at(m,T(H("st/gen_jpunch2","punch",.6),.55,.08),49,-5); at(m,T(H("st/gen_jslash2","slice",.45),.8,.1),66,-12); return m
def dawn():
    m=Mix(5); m.put(L("st/gen_charge1"),8,-17); m.hush(77,81); at(m,T(H("st/gen_beam4","slice",.45,bass=1.6),.85,.06),82,-6); return m
def claw():
    m=Mix(5); at(m,T(L("DSGNStngr_Action Deploy Units Sword",.1,1.2),.3,.1),62,-17); m.hush(69,70); at(m,H("st/gen_jslash2","punch",.8),75,-5); return m
def mix():                                                                              # Bloom
    m=Mix(7); m.put(L("Button Arp Twinkle"),22,-20); m.put(L("leaf2"),98,-21); m.hush(150,180); m.put(L("b_magic3"),180,-8); m.put(L("Button Arp Twinkle"),280,-21); return m
if __name__=="__main__":
    n=sys.argv[1]; globals()[n]().save(n,.85)
