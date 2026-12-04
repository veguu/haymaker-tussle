"""Dawn Cannon's body: a Kamehameha, made with joint turns. The chest throws the arms; hands are only ever placed in front of the chest."""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fk,strike
HIT,OFF,END=82,130,235
R=lambda x,y,z,m=.6,t=0: fk.aim("Right Arm",(x,y,z),m,t)
L=lambda x,y,z,m=.6,t=0: fk.aim("Left Arm",(x,y,z),m,t)
def build():
    #        turn  lean tip   x    y    z
    T=[(0,  (-12,  3,  0,   0, -.03, 0)),
       (5,  (-20,  8,  0,   0, -.16, .05)),            # dips before it opens
       (12, ( 24,-19,  4,  .1, -.06, .38)),            # chest flung open, weight on the back leg
       (17, ( 26,-21,  4,  .1, -.08, .40)),
       (25, (-18, 29,  0,   0, -.28,-.42)),            # everything closes forward: palms meet
       (34, (-90, 12,  8,   0, -.46, .15)),            # the whole body rips round to its right
       (40, (-96, 14, 10,   0, -.52, .2)),
       (66, (-103,21, 13,   0, -.66, .28)),            # sinks while the light grows
       (75, (-118,25, 15,   0, -.84, .42)),            # a last pull back
       (78, (-98, 25, 12,   0, -.80, .15)),
       (82, ( -4, 29,  0,   0, -.62,-1.15)),           # HA
       (87, ( 10, 33,  0,   0, -.62,-1.45)),
       (137,(  6, 39,  0,   0, -.76,-1.6)),            # only ever further in
       (151,(-14, 36,  0,   0, -.58,-1.45)),           # nothing left to push on
       (172,( 18, -9,  0,   0, -.04,-1.15)),
       (202,(-12,  3,  0,   0, -.03,-1.05)),(END,(-12,3,0,0,-.03,-1.05))]
    H=[(0,(0,0,0)),(END,(0,0,0))]
    LOOK=[(0,(0,2,0)),(12,(6,-10,4)),(25,(0,6,0)),(40,(0,4,0)),(75,(0,8,0)),(84,(0,10,0)),(137,(0,14,0)),(154,(-4,34,0)),(174,(0,-8,0)),(206,(0,2,0)),(END,(0,2,0))]
    A=[(0,(6,4,0)),(12,(165,55,0,0,.1,0)),(16,(170,52,0,0,.1,0)),              # right arm: high and wide, over the top, down onto the left palm
       (21,(135,10,0,-.1,.1,-.1)),(26,R(.35,.95,-1.95)),
       (35,R(.98,-.8,-1.62)),(66,R(1.0,-.85,-1.58)),(76,R(1.08,-.8,-1.4)),
       (79,R(1.15,-.1,-1.25)),(83,R(.66,1.5,-1.78)),(89,R(.64,1.68,-1.7)),(137,R(.64,1.86,-1.56)),
       (154,(38,12,0)),(174,(-14,16,0)),(204,(6,4,0)),(END,(6,4,0))]
    B=[(0,(14,5,0)),(12,(-44,55,0,0,0,.1)),(16,(-48,52,0,0,0,.1)),             # left arm: low and wide, under, up to meet it
       (21,(30,22,0)),(26,L(-.35,.1,-1.95)),
       (35,L(.22,.3,-1.8)),(66,L(.28,.28,-1.78)),(76,L(.34,.34,-1.66)),
       (79,L(0,.55,-1.7)),(83,L(-.66,1.45,-1.78)),(89,L(-.64,1.63,-1.7)),(137,L(-.64,1.81,-1.56)),
       (155,(44,12,0)),(175,(-10,14,0)),(204,(14,5,0)),(END,(14,5,0))]
    feet={1:[(0,3,.52,.25,-14),(12,78,.3,.95,-40),(88,158,.5,-.15,0),(171,999,.52,-.8,-10)],-1:[(0,14,-.52,-.2,-8),(22,75,-.25,-.75,-20),(83,184,-.5,-1.85,0),(198,999,-.52,-1.3,-8)]}
    return strike.make({"Torso":T,"Head":H,"Right Arm":A,"Left Arm":B},feet,END,LOOK)
def push(t):
    """the beam slides the fighter back over the floor, starting and ending softly"""
    u=min(max((t-HIT-4)/(OFF+6-HIT-4),0.),1.); m=np.eye(4); m[2,3]=2.3*u*u*(3-2*u); return m
def fighter(): return [{p:push(t)@m for p,m in w.items()} for t,w in enumerate(build())]
def victim(hit,root):
    """sees the light, braces behind both arms, and is carried off"""
    T=[(0,(8,2,0)),(50,(4,-2,0)),(hit-8,(-14,10,0,0,-.28,.1)),(hit+4,(-16,14,0,0,-.3,.15)),(hit+12,(-6,-26,0,0,-.1,.3)),(END,(-6,-30,0,0,0,.3))]
    A=[(0,(5,4,0)),(50,(14,8,0)),(hit-8,R(.3,1.15,-1.5)),(hit+4,R(.3,1.1,-1.4)),(hit+13,(120,50,0)),(END,(135,55,0))]; B=[(0,(8,4,0)),(52,(10,8,0)),(hit-6,L(-.25,.7,-1.6)),(hit+4,L(-.25,.7,-1.5)),(hit+14,(105,55,0)),(END,(125,60,0))]
    H=[(0,(0,0,0)),(END,(0,0,0))]; W=strike.make({"Torso":T,"Head":H,"Right Arm":A,"Left Arm":B},{1:[(0,hit-20,.52,.2,-8),(hit-10,999,.5,.75,-14)],-1:[(0,999,-.52,-.15,6)]},END,[(0,(0,2,0)),(hit-8,(0,8,0)),(hit+12,(0,-18,0)),(END,(0,-20,0))])
    return [w if root(t) is None else {p:root(t)@m for p,m in w.items()} for t,w in enumerate(W)]
if __name__=="__main__":
    import act,flowcopy as F,joints; W=build(); act.check(W,"dawn"); print("roughness %.3f"%F.jerk(W)); joints.outside(W[:210],"dawn"); fk.save(W,"out/move.npz"); fk.save([fk.still(W[f]) for f in(0,7,13,19,26,32,38,50,64,75,79,82,86,100,128,136,146,158,170,200)],"out/w.npz")
