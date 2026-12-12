"""The sound of each skill (version 3, stereo): one sound per moment, quiet in between.  python tools/sounds.py <skill>
The owner, 2026-12-03: "a lot of them sound kinda low quality, like youd hear in an old anime ... not very crisp", with King Crimson's sound collection as the target and the fire hit as the best of mine.
Each hit = one body with the first instant of a bright designed sound on its front (crispmix.hit), chosen by tools/crisprank.py against that collection. No pitching, no muffling, no mono."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crispmix import Mix, load as L, fade as T, hit as H, top, band, finish
def at(m,x,frame,db): m.put(x,frame,db,at=top(x))                                        # the loudest instant lands on that frame
# Version 4. The owner on version 3: "idk why they are all so bassy and electric sounding, i just gave the jojo stuff as an example for crispness". So: natural sounds, chosen by
# what the thing IS and then by clarity (tools/clean.py), nothing electric, rumble under 75 Hz removed, nothing added.
# out in the open: recordings in one channel get a light outdoor tail (the Mushoku Tensei lightning spell the owner sent is wide, natural and rings on)
O=lambda x: finish(x,crack=0,sub=0,room=.13,tail=1.0,glue=0)
N=lambda name,a=0.,b=None,lo=75: O(band(L(name,a,b),lo=lo))
# Version 5. The owner: "using the sfx generator will be more reliable ... i want like a sorta consistent style of sfx". All made by ElevenLabs with the same style sentence
# ("clean, crisp, natural fighting game sound effect"); only the fire hit is the premade one the owner likes best, and the others are judged beside it.
G=lambda n,lo=70,hi=0: band(L("st/gen_s_"+n),lo=lo,hi=hi)
# Version 6 (2026-12-04). The owner: "almost everything we made as practice feels super light and not very imapctful". Three pick rounds showed no generated
# punch passes ("a snap", "a thud", "impactful but doesnt sound anything like a punch"), and punches built the way their November picks were do ("impactful",
# "heavy, like a last hit"): sfx-lab/build_family1.sh. So the punch in a skill is a FIST FAMILY punch. At the same peak a family punch is about 7 dB louder
# than the generated one was (it stays loud for 80 ms, not 20), so it goes in at the peak where it is exactly as loud as the old one: only the sound changes.
# A second number on the command line raises the punch by that many dB (python tools/sounds.py cosmo 3 -> out/sfx/cosmo_up3.wav), one step at a time.
# A family punch is put by where it STARTS (its level first passes a quarter of its peak), not by its loudest moment: the skill punch's body peaks
# 86 ms after its crack, and at() had the whole punch land 5 frames before the fist did.
P=lambda n: L("../../../../sfx-lab/"+n)
def loud_at(x,within=4.):
    """seconds into a sound at which it first comes within `within` dB of its loudest (5 ms steps): its boom"""
    e=np.sqrt((x[:len(x)//240*240]**2).reshape(-1,240,2).mean((1,2))); return float((e>e.max()*10**(-within/20)).argmax())*.005
def heavy_at(x,hi=250,within=3.):
    """seconds into a sound at which its LOW end (under `hi` Hz) first comes within `within` dB of its heaviest, in 20 ms steps: where a thump lands.
    loud_at() is fooled by a deep sound with a lead-in: in 5 ms steps one swing of a 43 Hz wave counts as the loudest moment (a grab's soft start, 2026-12-05)."""
    y=band(x,hi=hi); e=np.sqrt((y[:len(y)//960*960]**2).reshape(-1,960,2).mean((1,2))); return float((e>e.max()*10**(-within/20)).argmax())*.02
def boom(m,x,frame,db):
    """put a sound so that its BOOM lands on that frame. The owner, 2026-12-04, on a beam whose rise I had put on the shot: "the beam part comes slightly late,
    with the initial boom coming after the beam shoots rather than at the same time or right before"; and on a burst: "best but kinda delayed"."""
    m.put(x/np.abs(x).max(),frame,db,at=loud_at(x))
def cutfade(x,a,b,out=.04,inn=.004):
    """the part of a sound from a to b seconds, with a short fade in and out"""
    y=x[int(a*48000):int(b*48000)].copy(); i=max(1,int(inn*48000)); o=max(1,int(out*48000)); y[:i]*=np.linspace(0,1,i)[:,None]; y[-o:]*=np.linspace(1,0,o)[:,None]; return y
def as_loud(x,ref,db,rel=0.):
    """the peak level at which `x` is `rel` dB louder than `ref` played at `db` peak (loudest 0.4 s of each)"""
    return db+ladder.loud_hit(ref/np.abs(ref).max())-ladder.loud_hit(x/np.abs(x).max())+rel
def hit(m,x,frame,db):
    e=np.sqrt((x[:len(x)//48*48]**2).reshape(-1,48,2).mean((1,2))); m.put(x,frame,db,at=float((e>.25*e.max()).argmax())/1000)
UP=float(sys.argv[2]) if len(sys.argv)>2 else 0.
# Version 7 (2026-12-04), from the owner's blind pairs of whole mixes. Ink Rise: the family punch n3 beat the generated one, and 3 dB louder beat that, so it
# is n3 at +3. Star Crusher: the OLD mix beat the skill punch s2, and s2 3 dB louder was worse still, so the generated punch is back until a family punch
# beats it there (s2's "bright part vanishes too fast", and its lows run 245 ms into the galaxy sound that follows 12 frames later).
# A third word tries another family punch in a skill at the old punch's loudness: python tools/sounds.py cosmo 0 family1/n4 -> out/sfx/cosmo_n4.wav
import ladder
PUNCH=sys.argv[3] if len(sys.argv)>3 else ""
CATCH=sys.argv[4] if len(sys.argv)>4 else ""                                           # Cube Spike pacing test only: a file in out/sfx/catch1 for the catch
CATCH_DB=float(sys.argv[5]) if len(sys.argv)>5 else -8.                                # ... and how loud it is against the slam, in dB
def ring(x,tail=1.,db=-3.,hi=9000):
    """A sound whose upload stops while it is still loud dies away instead of stopping: its own last 0.3 s smeared into a stereo tail that falls 60 dB
    in `tail` seconds, starting `db` against the level it ended at. Nothing before its end changes."""
    k=int(tail*48000); n=len(x); ir=np.random.default_rng(7).standard_normal((k,2))*np.exp(-np.arange(k)/48000/(tail/6.9))[:,None]; ir=band(ir,lo=120,hi=hi); ir/=np.sqrt((ir**2).sum(0))
    a=int(.3*48000); src=np.zeros((n,2)); src[-a:]=x[-a:]*np.linspace(0,1,a)[:,None]; m=n+k; wet=np.fft.irfft(np.fft.rfft(src,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)
    y=np.zeros((m,2)); o=int(.06*48000); y[:n]=x; y[n-o:n]*=np.linspace(1,0,o)[:,None]; r=lambda z: np.sqrt((z**2).mean())+1e-9; q=int(.15*48000)
    return y+wet*r(x[-q:])/r(wet[n:n+q])*10**(db/20)
# Version 8 (2026-12-04). Star Crusher: the skill punch s5 (deep body, bright crack) beat the old mix; the two sharp M1s lost to it. Ink Rise: +3 stays,
# +6 is "too loud, could be fine for a huge hit but not a regular one".
# Measured the same day: every generated main hit plays with almost nothing under 90 Hz, because G() cuts its lows at 60 to 300 Hz (the old "little bass" rule),
# while every hit the owner likes is sub-led. M() is a skill's main hit; the word `lows` in place of a punch name builds the mix with those cuts off
# (python tools/sounds.py moon 0 lows -> out/sfx/moon_lows.wav), to be judged against the mix as it is. Nothing else changes.
LOWS=PUNCH=="lows"; PUNCH="" if LOWS else PUNCH
M=lambda n,lo=70,hi=0: G(n,0 if LOWS else lo,hi)
def punch(m,frame,old,fam="",up=0.):
    """the skill's punch: `old` is the generated one it had (-5 dB peak, by its loudest moment); a family punch goes in exactly as loud as that, plus `up` dB"""
    f=PUNCH or fam
    if not f: at(m,old,frame,-5); return
    if f=="old": at(m,old,frame,-5); return
    x=P(f); x=x/np.abs(x).max(); hit(m,x,frame,-5+ladder.loud_hit(old/np.abs(old).max())-ladder.loud_hit(x)+up+UP)
def cosmo():
    m=Mix(5); m.put(G("gather2",150),24,-17); m.hush(62,108); punch(m,110,G("punch1"),"family3/s5"); at(m,G("light2",95),122,-9); return m                    # a star gathers; the punch; the galaxy opens
def cross():
    m=Mix(5); at(m,G("claw2",150,9000),60,-15); m.hush(95,112); at(m,L("ref/Roblox_Fire_Fury_FireHit"),116,-6); return m                            # the run; the fire hit the owner likes best
def thunder():
    # Until 2026-12-05 (generated sounds, chosen without the picture): m=Mix(5); at(m,G("claw1",150,7000),29,-20); at(m,T(G("thunder1",120),.4,.15),67,-12); m.hush(84,88); at(m,M("thunder2",60),91,-5); return m
    # Round thunder1, the owner's marks, on a beat plan read from the film's frames (plans/03 Thunder Fall.md). Leap: 6 good (id 111267269494887, "Cloth Burst Dash" by
    # GleonoffG); 2 good but "cuts off too short". Cloud: 8 "best" (id 118476866023708, "lightning charge" by dekmai4). Bolt: 14 the only good of 9 (id 71871380893527,
    # "combat_melee_electricmiss" by BWMixezz); the quarter-second ones "toooo short". Landing: four good; 27 is used (id 118831161874739, "Lightning Impact" by GleonoffG):
    # its crack leads and a deep roll follows for two seconds, like thunder; THUNDER_SMASH=smash_114410445924044 is the deep short one. Sparks: none good, so none.
    # Each sound ends with its picture: the leap is faded by frame 60, the cloud is cut dead at 64 (a hole before the bolt), the bolt is gone by 84 (a dip while the
    # body curls), the landing rings out. Loudness against the landing: bolt 6 dB under, leap and cloud 12 under.
    if os.environ.get("THUNDER_REBUILT"):
        # The rebuilt move (plans/03 Thunder Fall - retime.md, "Thrown away; rebuild plan", 2026-12-06): crouch 0 to 30, launch 30, the ball grows 44 to 118 and holds,
        # he throws himself down at 132, the fist hits the floor at 158. The owner: "a strong crouch jump with impact", "no boom for when the player slams down".
        # So the launch has a thump under its whoosh, the ball has the charge sound for as long as it grows and holds (cut as he lets go), the release has the
        # electric crack, and the landing is the loudest by a clear margin.
        D=lambda n: L("thunder1/"+n); m=Mix(7.); sm=D("smash_118831161874739"); sm=cutfade(sm,max(0.,loud_at(sm)-.07),len(sm)/48000,out=.05,inn=.01); boom(m,sm,158,-5)
        th=L("cube1/slam_81133751975280"); th=cutfade(th,0,loud_at(th)+.3,out=.2); boom(m,th,30,as_loud(th,sm,-5,-9))
        lp=cutfade(D("leap_70978330928603"),0,.6,out=.2); boom(m,lp,31,as_loud(lp,sm,-5,-11))
        ch=D("cloud_118476866023708"); cl=cutfade(ch,0,88/60,out=.04); m.put(cl/np.abs(cl).max(),44,as_loud(cl,sm,-5,-12),at=0.)
        bo=cutfade(D("bolt_71871380893527"),0,.42,out=.14); boom(m,bo,132,as_loud(bo,sm,-5,-5)); return m
    if os.environ.get("THUNDER_NEW"):
        # The reworked move (plans/03 Thunder Fall - retime.md, 2026-12-06): cloud from 6, leap 30, bolt 46, he hangs and charges to 110, holds to 150, falls 152, lands 158.
        # The owner: "there should be like a crackling lightning sound as he holds the charged shot, so its not just silence": the crackling part of the charge
        # they marked best (from 0.5 s in) plays under the hold, 14 dB under the landing, and stops four frames before he lets go.
        D=lambda n: L("thunder1/"+n); m=Mix(9.); sm=D("smash_118831161874739"); sm=cutfade(sm,max(0.,loud_at(sm)-.07),len(sm)/48000,out=.05,inn=.01); boom(m,sm,158,-5)
        lp=cutfade(D("leap_"+os.environ.get("THUNDER_LEAP","70978330928603")),0,.6,out=.2); boom(m,lp,30,as_loud(lp,sm,-5,-11))
        ch=D("cloud_118476866023708"); cl=cutfade(ch,0,38/60,out=.03); m.put(cl/np.abs(cl).max(),6,as_loud(cl,sm,-5,-13),at=0.)
        bo=cutfade(D("bolt_71871380893527"),0,.9,out=.4); boom(m,bo,46,as_loud(bo,sm,-5,-6))
        cr=cutfade(ch,.5,2.0,out=.05,inn=.2); m.put(cr/np.abs(cr).max(),56,as_loud(cr,sm,-5,-13),at=0.); return m      # the crackle runs from 56 to 146: the hang and the hold; four frames of quiet before the flash
    if os.environ.get("THUNDER_SLOW"):
        # A pacing test (2026-12-05). The owner on the film with their marks: "the thunder has the same problems as the cube, the whole move has toooo fast pacing and
        # feels no impact cuz it happens so quick" and "i think timing is VERY important in this". tools/retime.sh stretches the footage (pieces
        # 0:27:1.3 27:50:1.4 50:66:3 66:72:2 72:84:3 84:90:1 90:96:3 96:124:1.6 124:240:1), which puts the leap on film frame 35, the cloud from 45, the bolt on 115,
        # the curl 127 to 163, the fall 163 to 169 and the landing on 169. With that room the sounds play nearly whole: the leap all of it, the charge for 1.1 s and
        # cut dead two frames before the bolt, the bolt for 0.7 s, then a real silence of five frames before the landing.
        # The owner on that test: "u made the pacing for the startup too long; the leap is slow and the charge is also slow. what i mean is i want there to be more of
        # a delay between the move finishing charging and the person attacking, to show that the power is heavy and cannot be thrown/handled easily".
        # Version 2: the squat and the rise at their own speed, the hang 1.3 times; the time goes AFTER the bolt, into the curl (12 frames become 60: one second of
        # holding the power). Pieces 0:50:1 50:66:1.3 66:72:1.5 72:84:5 84:90:1 90:96:3 96:124:1.6 124:240:1 : leap 27, cloud 34, bolt 71, curl 80 to 140, landing 146.
        # The bolt plays whole and dies away over the hold; the last frames before the fall are silent.
        D=lambda n: L("thunder1/"+n); m=Mix(8.5); sm=D("smash_118831161874739"); sm=cutfade(sm,max(0.,loud_at(sm)-.07),len(sm)/48000,out=.05,inn=.01); boom(m,sm,146,-5)
        lp=cutfade(D("leap_111267269494887"),0,.62,out=.25); boom(m,lp,27,as_loud(lp,sm,-5,-12))
        cl=cutfade(D("cloud_118476866023708"),0,35/60,out=.03); m.put(cl/np.abs(cl).max(),34,as_loud(cl,sm,-5,-11),at=0.)
        bo=cutfade(D("bolt_71871380893527"),0,1.0,out=.35); boom(m,bo,71,as_loud(bo,sm,-5,-6)); return m
    D=lambda n: L("thunder1/"+n); m=Mix(6.5); sm=D(os.environ.get("THUNDER_SMASH","smash_118831161874739")); sm=cutfade(sm,max(0.,loud_at(sm)-.07),len(sm)/48000,out=.05,inn=.01); boom(m,sm,90,-5)   # its crackle lead-in began on frame 82, over the curl: it now starts on 86, with the fall
    lp=cutfade(D("leap_111267269494887"),0,.55,out=.22); boom(m,lp,27,as_loud(lp,sm,-5,-12))
    cl=cutfade(D("cloud_118476866023708"),0,.5,out=.03); m.put(cl/np.abs(cl).max(),34,as_loud(cl,sm,-5,-12),at=0.)
    bo=cutfade(D("bolt_71871380893527"),0,.3,out=.1); boom(m,bo,66,as_loud(bo,sm,-5,-6)); return m
def tidal():
    m=Mix(5); at(m,G("claw1",150,7000),44,-19); at(m,G("waveb1",60),61,-6); return m
def inkrise():
    m=Mix(5); at(m,G("claw2",150,7000),41,-18); m.hush(45,46); punch(m,49,G("punch2"),"family1/n3",3); return m
# Version 9 (2026-12-04), Dawn Cannon's beam, after the owner on the old one: "not fitting for a beam ... the release part sounds bad and muffled and nothing
# like a laser shot ... the charge up sounds only like a glint ... look at any anime beam like cero or kamehameha". Measured: a charge holds or grows and the
# release jumps about 8 dB and then HOLDS; the old charge fell 40 dB in a second and the old release was near its loudest for 0.45 s.
# Charge: sfx-lab/beam/charge_growl.wav, the blend the owner picked from a seven-step ladder (best=2: nearly all deep growl, a little rising whine). Its last
# 1.15 s, so it ends at its peak two frames before the beam fires. Release: sfx-lab/beam/fire_deep.wav, placed by where it starts, 7 dB over the charge's peak.
# `old` as the punch word builds the mix as it was (python tools/sounds.py dawn 0 old -> out/sfx/dawn_old.wav).
B=lambda n: L("../../../../sfx-lab/beam/"+n)
def dawn():
    m=Mix(5)
    if PUNCH=="old": m.put(G("gather1",150),12,-17); m.hush(76,80); at(m,M("light1"),84,-6); return m
    if PUNCH=="mine":                                                                  # version 9, my choices, rejected: "arent fitting for the move at all"
        c=B("charge_growl"); c=c[-int(1.15*48000):].copy(); k=int(.06*48000); c[:k]*=np.linspace(0,1,k)[:,None]
        m.put(c,13,-12); hit(m,B("fire_deep"),84,-5); return m
    # Version 11 (2026-12-04): the OWNER'S OWN PICKS, after "it has less to do with audio quality and more to do with audio selection". They searched Roblox's
    # audio for the plain words "charge up" and "beam" (any creator) and chose by ear: "cyber charge up" (id 97447933582876, by yeeeeeetking, result 39 of the
    # search) and "Magic Beam explosion undertone" (id 128103678853892, by ElDroggo, result 23). Recorded in Studio into out/sfx/owner1/ (not in git: other
    # people's uploads; the game would use the ids). Both play whole and uncut. The charge starts on frame 14, where the plan's gather starts, and has died
    # away by frame 81, so the beat of quiet before the shot is its own. The beam swells for a fifth of a second, so it is placed with that rise on frame 82
    # (the frame the beam opens), 7 dB louder than the charge.
    g=L("owner1/gather_97447933582876"); f=L("owner1/beam_128103678853892"); g=g/np.abs(g).max(); f=f/np.abs(f).max()
    m.put(g,14,-5-7+ladder.loud_hit(f)-ladder.loud_hit(g)); boom(m,f,81,-5); return m                 # the boom one frame before the beam opens (it was 12 frames after)
def claw():
    m=Mix(5); at(m,G("claw1",150,7000),61,-18); at(m,G("clawb1",90,8500),75,-7); return m
def moon_v2():                                                                         # the second Moonburst's mix, replaced 2026-12-07
    m=Mix(5); at(m,G("moonthrow3",150,9000),55,-17); at(m,G("mblock1",140),75,-15); m.hush(101,106); at(m,M("mburst1",110),107,-5); return m
def moon_v3():                                                                         # the third Moonburst's mix, replaced 2026-12-07
    V=lambda n: L("moon2/"+n); m=Mix(6.8); burst=V("burst_glimpse_finisher"); B=-3.
    charge=cutfade(V("charge_cosmic_orb_3"),0,(104-12)/60,out=.03); m.put(charge/np.abs(charge).max()*1.,12,as_loud(charge,burst,B,-9))
    boom(m,V("throw_carian"),104,as_loud(V("throw_carian"),burst,B,-6))
    boom(m,V("clash_severed_universe"),136,as_loud(V("clash_severed_universe"),burst,B,-8)); m.hush(207,209)
    pu=L("hit1/victim_impact"); boom(m,pu,210,as_loud(pu,burst,B,-4)); m.hush(217,223)
    boom(m,burst,224,B); tw=V("twinkle_crystal_3"); boom(m,tw,262,as_loud(tw,burst,B,-16)); return m
def moon():
    # Moonburst, fourth version (plans/08 Moonburst - rebuild.md). The owner on the third's slice: "sounds non existent, it does like a low boom but i want
    # it to have a more impact, maybe slashlike since its thin". Three short sharp candidates were filmed on the slice; the owner picked C (2026-12-07).
    # Every sound is a Roblox library sound (recordings in out/sfx/moon2/, not in git; the game would use the ids), one per event, quiet between, the
    # burst the loudest. The new timing: the slice at 136, the crashing leap's punch at 208, a 0.9 s sink-in, the burst at 262.
    #   wind-up 12-104  138768338499130 "Cosmic Orb Charge 3" (GleonoffG): rises for 1.4 s and holds; cut dead at the release
    #   throw   104     137676109228596 "carian sword magic slash": loudest on the release, carries 0.8 s, the flight
    #   slice   136     110036535974563 "Energy Clash": the owner's pick C, a 44 ms attack; louder than the third's catch, the second loudest after the punch
    #   punch   208     96359585058783  victim_impact (owner, hit1: "i like this"), left to ring into the sink-in, hushed just before the burst
    #   burst   262     115262706111822 "GlimpseOfPowerFinisherExplode" (GleonoffG): 7 s with a long bright tail, played whole
    #   glitter 300     132381858621446 "Magic crystal sparkle sound effect 3": quiet, while the small moons fall
    V=lambda n: L("moon2/"+n); m=Mix(6.8)
    burst=V("burst_glimpse_finisher"); B=-3.
    charge=cutfade(V("charge_cosmic_orb_3"),0,(104-12)/60,out=.03); m.put(charge/np.abs(charge).max()*1.,12,as_loud(charge,burst,B,-9))
    boom(m,V("throw_carian"),104,as_loud(V("throw_carian"),burst,B,-6))
    sl=V("clash_energy_clash"); boom(m,sl,136,as_loud(sl,burst,B,-5)); m.hush(205,207)
    pu=L("hit1/victim_impact"); boom(m,pu,208,as_loud(pu,burst,B,-4)); m.hush(255,261)
    boom(m,burst,262,B)
    tw=V("twinkle_crystal_3"); boom(m,tw,300,as_loud(tw,burst,B,-16))
    return m
# Version 10 (2026-12-04), Cube Spike. The owner on its generated sounds: "both are pretty bad, sounds like ping pong hits and none of them sound impactful at
# all". They then sorted the 70 sounds recorded from their own downloaded effect files (sorting round pool1: 17 good, 22 ok, 30 bad); every sound here is one
# they marked GOOD. Each goes in as loud as the generated sound it replaces, plus their rule from Ink Rise (+3 dB a regular hit, +6 "a huge hit"): the spike
# as it was, the slam +3, the house-sized landing +6. `old` as the punch word builds the mix as it was.
R=lambda n: L("ref/"+n)
def swap(m,old,frame,db,new,up=0.):
    """put `new` where `old` was: starting on that frame, and as loud as `old` was at `db` peak, plus `up` dB"""
    x=new/np.abs(new).max(); hit(m,x,frame,db+ladder.loud_hit(old/np.abs(old).max())-ladder.loud_hit(x)+up+UP)
def spike():
    m=Mix(5)
    if PUNCH=="old": at(m,G("csmack2",260),75,-12); at(m,M("cslam2",190),100,-6); m.hush(112,117); at(m,G("starb3",300),118,-9); at(m,G("ccatch2",150,8000),165,-19); return m
    if PUNCH=="mine":                                                                  # version 10, rejected: "arent fitting for the move at all"
        swap(m,G("csmack2",260),75,-12,R("Roblox_HumanoidRoot_punch2")); swap(m,G("cslam2",190),100,-6,R("Combat_Impact_Impact19"),3); m.hush(112,117)
        swap(m,G("starb3",300),118,-9,R("Roblox_Fire_Fury_Explosion3"),6); m.put(R("Roblox_Fire_Fury_Rock_Debris"),130,-20); at(m,G("ccatch2",150,8000),165,-19); return m
    # Version 12 (2026-12-04): sounds the OWNER marked good FOR EACH BEAT, from a plain-word search of Roblox audio across all creators (sorting round cube1;
    # recordings in out/sfx/cube1/, not in git; the game would use the ids). The cube is "pure energy".
    #   spike  100038833815438 "Energy Cascade Hit": "very nice, impactful and fitting for the energy style"
    #   fall   138890894929151 "Whoosh2": the one of the two good whooshes that swells (0.22 s to its loudest), peaking 3 frames before the slam
    #   slam   81133751975280 "ground slam hard sfx": "best". It rings 1.4 s, and the burst comes 18 frames later, so it is faded out over frames 108 to 117
    #   burst  121266165210124 "Psychic energy burst": "best but kinda delayed": it holds for 0.4 s before its boom, so it starts just before the boom
    #   toss   119868279005714 "Thrown Spin" was only ok: "sounds good but has multiple whooshes? should just be one": its first whoosh alone (my cut)
    #   catch  nothing yet: "none have an actual catch sound only sparkle"
    # Every loud moment is on its frame (boom), the slam is the loudest, and nothing is added.
    C=lambda n: L("cube1/"+n)
    if PUNCH=="slow":
        # A pacing test (2026-12-05). The owner on version 12: "the cube spike has potential but the sounds cut off so fast, i think the move itself spans way
        # too swwiftly so that it lacks impact". Same sounds, played nearly whole, for the footage slowed by tools/retime.sh:
        # 0:75:1 75:100:1.5 100:118:3.5 118:148:2 148:192:1 , which moves the slam from frame 100 to 113 and the burst from 118 to 176.
        m=Mix(8.5); sl=C("slam_81133751975280"); sp=C("spike_100038833815438"); w=C("fall_138890894929151"); b=C("burst_121266165210124"); t=loud_at(b)
        ts=L("catch1/toss_132679887057202"); boom(m,ts,24,as_loud(ts,sl,-5,-12)); boom(m,sp,75,as_loud(sp,sl,-5,-3))
        w=cutfade(w,0,loud_at(w,1.)+4/60,out=4/60); m.put(w/np.abs(w).max(),110,as_loud(w,sl,-5,-8),at=loud_at(w,1.))
        boom(m,cutfade(sl,0,loud_at(sl)+58/60,out=22/60),113,-5)                             # the slam rings a full second, gone 5 frames before the burst
        # The owner on the first cut of this test: "looking a lot better although the sound still cuts off before the move finishes". Measured: the burst's
        # upload stops 1.05 s after its boom while still at -5 dB (frame 239), and nothing sounded for the catch (253) or after; the footage runs to 280.
        # So the burst now plays whole and then rings on for a second (ring(): its own ending, dying away through the drifting cubes and the catch), and the
        # catch can have a sound of its own: python tools/sounds.py spike 0 slow <file in out/sfx/catch1> [dB against the slam, -14].
        # The owner, twice: "a weird ramp up sound like vwaaaaa ... right after the explosion before the catch", then, after I had trimmed the catch's lead-in,
        # "its still there ... i think its just faster and higher pitched". It was ring(): my own added tail, a wash of filtered noise that swells in as the
        # burst is cut. Nothing is added to the burst any more: this upload never dies away on its own (it roars within 6 dB of its loudest to its last
        # sample), so its own last 0.6 s is faded, evenly in dB, with the picture (the cubes are gone by frame 242).
        # The owner on that fade: "now the explosion ends very abruptly, maybe the explosion itslef is too short? ... it feels like a small impact rather than
        # a big one fitting of an actual explosion". It was: every search had been capped at 2 s. Round burst2 (explosions of 2 to 5 s that die away on their
        # own): good = 7 (Energy Orb Blast 1), 12 (Magic Heavy Explosion), 13 (big heavy explosion weight). The burst is one of those, WHOLE, nothing added
        # or faded: BURST=<file in out/sfx/burst2> in the environment picks another (default 7, the one whose loud part lasts as long as the picture's burst).
        # The owner on 7 in the film: "more hitting for a heavy SHOT like from a laser gun or projectile but not an explosion". It opens at full level with a
        # bright crack and is then only sub: a shot (its title says so: "Energy Orb Blast"). I had picked it because its LENGTH fitted. Default is now 12,
        # "Magic Heavy Explosion": it swells, peaks 0.6 to 1 s in and is 13 dB down after 1.8 s, so the footage gets a longer drift (retime pieces
        # 0:75:1 75:100:1.5 100:115:4.2 115:148:2 148:165:4 165:192:1) and the catch moves to frame 310: CATCH_AT in the environment is the thump's frame.
        # Measured in the film: with the catch 2 s after the boom and 14 dB under the slam it was only 3 to 6 dB over the explosion's rumble, which sits in
        # the same low band; so the catch comes 2.2 s after the boom and is 11 dB under the slam.
        # The owner on that film: "its not bad, but why is the explosion softer than the impact?" Because I had made it so: the beat plan (mine, never
        # put to them as a choice) had the slam as the loudest beat and the burst 2 dB under it by loudness, which is 3 to 5 dB under by plain level
        # since this explosion swells instead of cracking. The explosion is now the biggest beat: 3 dB over the slam by loudness (BURST_DB), level with
        # it by peak. Its rumble rose with it, so the catch is 3 dB up (8 under the slam) and a sixth of a second later (drift 148:165 at 4.5, contact on
        # frame 318, thump on 317) to stay clear of it.
        bn=os.environ.get("BURST","burst_133571008896378"); b2=L("burst2/"+bn); lv=min(-1.,as_loud(b2,sl,-5,float(os.environ.get("BURST_DB","3")))); m.put(b2/np.abs(b2).max(),176,lv,at=loud_at(b2)); print(bn,"at %.1f dB peak, boom %.2f s in, %.2f s long"%(lv,loud_at(b2),len(b2)/48000))
        # Round catch1 (2026-12-05), the owner's marks: catch 4 "best" (id 136839397636533, "Grab" by GleonoffG), toss 18 "best" (id 132679887057202,
        # one whoosh, played whole with its peak on the flick). Another catch for comparison: a fourth word, e.g. catch_80748167104321.
        # The owner on that film: "the catch sound is a little delayed, and also maybe that wasnt the right sound it seems high pitched". Two faults of mine.
        # (1) Late twice over: this grab is a soft low start, a mid swish, and only then its thump, 0.26 s in; boom() had put the soft start on the catch.
        # And tools/retime.sh was dropping frames, so the picture's catch was on frame 240, not 253 (fixed there: 253 is now true). The THUMP goes on the frame.
        # (2) High: at the catch the loudest thing was the burst's ring, a bright hiss as loud as the grab's own start. The ring is now darker (under 3 kHz) and
        # gone in 0.6 s, so the catch arrives in near quiet: "quiet before it", as the move's plan says.
        # The owner on that cut: "theres like a weird ramp up sound like vwaaaaa thats low right after the explosion before the catch, idk why its there".
        # Measured with the catch muted and not: it is the grab's own lead-in, 0.24 s of low sound (centre near 290 Hz) only 3 dB under its thump, starting
        # 14 frames before the catch just as the burst dies, so it reads as the explosion swelling back up. The catch now starts at its thump.
        k=L("catch1/"+(CATCH or "catch_136839397636533")); t0=max(0.,heavy_at(k)-.015); lv=as_loud(k,sl,-5,CATCH_DB); pk=np.abs(k).max(); k=cutfade(k,t0,len(k)/48000,out=.02,inn=.012); m.put(k,float(os.environ.get("CATCH_AT","317")),lv+20*np.log10(np.abs(k).max()/pk),at=.015)   # the thump exactly as loud as it was
        # Round land1 (2026-12-05), the owner's marks: landing 3 the only good of 11 (id 81710345021728, "Landing sound effect" by EtherealAshes1); settle 15 good
        # (id 84906457210393, "Energy Swing 4" by GleonoffG) and 13 good but "a little too impactful". The feet touch on frame 328; the camera is in on the fist by 338.
        # Both sit under the catch, which stays the event: the landing 17 dB under the slam (at 13 its peak matched the catch), its thump on the frame; the settle 15 under, its swell on 338.
        if os.environ.get("LAND","1")=="1":
            ld=L("land1/land_81710345021728"); t0=max(0.,heavy_at(ld)-.015); pk=np.abs(ld).max(); lv=as_loud(ld,sl,-5,float(os.environ.get("LAND_DB","-17"))); ld=cutfade(ld,t0,len(ld)/48000,out=.03,inn=.012); m.put(ld,328,lv+20*np.log10(np.abs(ld).max()/pk),at=.015)
            st=L("land1/"+os.environ.get("SETTLE","settle_84906457210393")); boom(m,st,338,as_loud(st,sl,-5,float(os.environ.get("SETTLE_DB","-15"))))
        # Frames from the picture itself (sheets cut from the film, 2026-12-05), for the pieces  0:75:1 75:100:1.5 100:115:4.2 115:148:2 148:192:1 :
        # the block starts to break up on source frame 115, three frames before the effect's BURST constant, so the slow stretch now ends there and the first
        # frame of the burst is film frame 176, where the boom already was; the cube touches the hand on 259 (source 165), and the thump is a frame before it.

        return m
    sl=C("slam_81133751975280"); sl=cutfade(sl,0,loud_at(sl)+17/60,out=9/60)
    boom(m,cutfade(C("toss_119868279005714"),0,.15),24,as_loud(cutfade(C("toss_119868279005714"),0,.15),sl,-5,-12))
    boom(m,C("spike_100038833815438"),75,as_loud(C("spike_100038833815438"),sl,-5,-3))
    w=C("fall_138890894929151"); w=cutfade(w,0,loud_at(w,1.)+4/60,out=4/60); m.put(w/np.abs(w).max(),97,as_loud(w,sl,-5,-8),at=loud_at(w,1.))
    boom(m,sl,100,-5)
    b=C("burst_121266165210124"); t=loud_at(b); b=cutfade(b,t-.03,t+30/60,out=10/60,inn=.02); boom(m,b,118,as_loud(b,sl,-5,-2)); return m
    swap(m,G("csmack2",260),75,-12,R("Roblox_HumanoidRoot_punch2"))                    # (unreachable: kept as the record of version 10's first line)
    swap(m,G("cslam2",190),100,-6,R("Combat_Impact_Impact19"),3); m.hush(112,117)        # the slam: a heavy low impact
    swap(m,G("starb3",300),118,-9,R("Roblox_Fire_Fury_Explosion3"),6)                    # it lands the size of a house
    m.put(R("Roblox_Fire_Fury_Rock_Debris"),130,-20); at(m,G("ccatch2",150,8000),165,-19); return m
def crossburn():                                                                          # remade 2026-12-06, timing approved ("yes the X works now, fit the sound")
    # two sounds and quiet between: the swipe peaks on the first cut through the target (85), the fire hit the owner likes best on the X (162).
    # Its two seconds carry the second stroke (172), the throw and the landing (227). The planned snap on the fist (160) is gone: two frames
    # before the hit it merged into it (cues.py heard one sound)
    m=Mix(6); at(m,G("claw2",150,9000),85,-15); m.hush(110,158); at(m,L("ref/Roblox_Fire_Fury_FireHit"),162,-6); return m
def mix():                                                                              # Bloom
    m=Mix(7); m.put(L("Button Arp Twinkle"),22,-20); m.put(L("leaf2"),98,-21); m.hush(150,180); m.put(L("b_magic3"),180,-8); m.put(L("Button Arp Twinkle"),280,-21); return m
if __name__=="__main__":
    n=sys.argv[1]; globals()[n]().save(n+("_"+os.path.basename(PUNCH) if PUNCH else "")+("_up%g"%UP if UP else "")+("_lows" if LOWS else ""),dict(thunder=.62,tidal=.8,dawn=.8).get(n,.85))
