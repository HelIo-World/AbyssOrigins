"""Blender edits on the existing head topology. Down is positive in the elevations."""
def riko(E):
    # Skull, rim and ears. Keep support points of wire and ear in one Edit session.
    with E(range(67),'Riko / temple and lower jaw') as ed:
        ed.mirrored(0,(110,245,5), (2.7,3.3,1.8),56)
        ed.mirrored(0,(83,252,91), (3.2,4.4,5.2),62)
        ed.mirrored(0,(99,270,25), (3.6,2.1,4.3),64)
        ed.mirrored(0,(56,308,63), (2.3,.1,1.4),54)
        ed.pick(0,(0,322,88)).shift((0,-1.4,-3.4),63)
        ed.pick(0,(0,309,44)).shift((0,-3.1,2.5),50)
        ed.mirrored(0,(56,290,-32),(-1.9,6.2,-1.4),57)
        ed.pick(66,(0,322,-44)).shift((0,0,-5.6),70)
        ed.mirrored(66,(39,329,7),(-3.7,0,1.8),45)
        ed.pick(66,(0,323,35)).shift((0,0,4.1),52)
        # Tuck the helix into the side, preserving the temple arm.
        for j,s in ((10,-1),(22,1)):
            ed.pick(j,(135*s,229,6)).shift((-4.4*s,4.4,3.3),46)
            ed.pick(j,(121*s,257,19)).shift((-3.1*s,-1.9,3.2),27)
    with E(range(34),'Riko / muzzle and lip corners') as ed:
        ed.pick(0,(0,237,129)).shift((0,.3,1.6),22)
        ed.pick(0,(0,247,123)).shift((0,-.5,-.7),14)
        ed.pick(0,(0,261,125)).shift((0,0,1.33),35)
        ed.pick(0,(0,290,117)).shift((0,0,1.77),31)
        ed.pick(0,(0,302,110)).shift((0,0,-.28),16)
        ed.mirrored(0,(28,262,119),(-.78,-.15,-.55),25)
        ed.pick(0,(26,258,119)).shift((.6,-.98,0),22)
        # Place the aperture a little farther down on the vault.
        ed.many([*range(15,21),*range(27,33)]).shift((0,4.6,1.2),30)
        ed.mirrored(0,(78,188,92), (3.8,-1.4,-1.6),38)
        ed.mirrored(0,(79,218,99), (1.5,-2.1,-2.8),32)
        ed.mirrored(0,(56,176,109),(-.6,1.2,1.2),29)
        ed.mirrored(0,(37,219,116), (-1.1,1.1,.6),21)
        for j,s in ((21,-1),(33,1)):
            ed.many([j]).shift((0,4.1,1.6),19)
            ed.pick(j,(56*s,156,113)).shift((1.7*s,-1.25,.25),27)
            ed.pick(j,(31*s,162,119)).shift((.2,-1.6,0),19)
    # Tip of the lamp and the copper band remain attached.
    with E(range(67,258),'Riko / lift back of helmet') as ed:
        ed.many(ed.ids).tilt('X',2.15,(0,150,0))
        ed.many(ed.ids).scale((1.,.981,.968),(0,154,13))
        ed.many(ed.ids).shift((0,-13.6,5.1))
    with E(range(258,309),'Riko / seat crown') as ed:
        ed.take(lambda j,x,y,z:y<166 and z<-65).shift((0,1,7.8),83)
        ed.take(lambda j,x,y,z:y<180 and z<-82).scale((.96,1,1),(0,168,-102),56)
    # Shape the negative spaces between individual locks rather than
    # moving a single fringe slab. Highlights stay with their parent lock.
    with E([309,310,327,332,333],'Riko / centre-left') as ed:
        ed.pick(309,(-24,173,129)).shift((-11.2,.7,3.1),42)
        ed.pick(332,(5,160,136)).shift((11.7,3.1,-1.2),32)
    with E([311,312,328,334],'Riko / long lock') as ed:
        ed.pick(311,(35,175,130)).shift((-1.74,9.63,.7),44)
        ed.pick(311,(20,132,142)).shift((-4.2,1.13,2.3),35)
    with E([313,314,315,316,317,318,330,337],'Riko / outer sweep') as ed:
        ed.pick(313,(-63,168,118)).shift((4.4,-10.9,4.1),35)
        ed.pick(315,(-83,163,95)).shift((1.47,5.17,10.53),31)
        ed.pick(315,(-65,158,111)).shift((-2.6,-3.7,5.8),20)
        ed.pick(317,(-88,178,91)).shift((2.6,9.82,6.5),24)
    with E([*range(319,327),329,331,335,336],'Riko / parting') as ed:
        ed.pick(319,(52,160,119)).shift((-4.7,-7.8,5.9),25)
        ed.pick(321,(74,161,103)).shift((8.2,12.4,5.2),36)
        ed.pick(323,(100,177,71)).shift((5.5,15.4,1),32)
    with E(range(338,356),'Riko / curl in front of ear') as ed:
        for j,s in ((338,-1),(347,1)):
            ed.pick(j,(96*s,207,99)).shift((-4.5*s,7.1,6.4),36)
            ed.pick(j+2,(111*s,233,89)).shift((-3.1*s,7.6,5.9),36)
            ed.pick(j+4,(135*s,221,47)).shift((1.3*s,-8.3,3.1),49)

def reg(E):
    # Work down from the low ear, cupping the mandibular plane under
    # the cheek. The deliberate square cheek markings follow that surface.
    with E([*range(12),*range(28,36),122],'Reg / jaw and occiput') as ed:
        ed.mirrored(0,(116,297,39), (3.3,3.8,4.3),52)
        ed.mirrored(0,(96,322,45), (1.42,2.7,3.7),63)
        ed.mirrored(0,(81,309,100), (2.,.8,3.3),42)
        ed.mirrored(0,(47,353,80),(1.35,.4,.9),50)
        ed.pick(0,(0,362,102)).shift((0,-.45,-2.7),65)
        ed.pick(0,(0,353,62)).shift((0,-1.48,2.3),43)
        ed.mirrored(0,(74,322,-26),(-2.2,4.3,-2.6),52)
        ed.pick(122,(0,361,40)).shift((0,0,5.2),57)
        ed.pick(122,(0,351,-46)).shift((0,0,-5.3),66)
        ed.pick(0,(0,282,137)).shift((0,1.32,-1.16),19)
        ed.pick(0,(0,296,129)).shift((0,-.39,-1.14),15)
        ed.pick(0,(0,317,129)).shift((0,-.16,1.89),30)
        ed.pick(0,(0,341,124)).shift((0,0,.4),18)
        ed.mirrored(0,(23,330,124),(.55,.18,-1.1),19)
        for j,s in ((28,1),(32,-1)):
            ed.pick(j,(154*s,248,18)).shift((-.42*s,-4.6,-4.4),42)
            ed.pick(j,(134*s,281,8)).shift((-3.8*s,-1.3,2.1),31)
    # Keep the iris reference unaffected in XY. Roll the socket around
    # the temple, retaining the complete Blink key on the corneal rings.
    with E([0,*range(12,28)],'Reg / sockets and pewter brows') as ed:
        ed.mirrored(0,(94,257,91),(0,0,-5.4),56)
        ed.mirrored(0,(66,233,108),(0,0,1.7),44)
        ed.many([13,14,21,22]).shift((0,8.8,2.4),23)
        for j,s in ((13,1),(21,-1)):
            ed.pick(j,(35*s,191,123)).shift((.8*s,1.2,.2),24)
            ed.pick(j,(63*s,188,109)).shift((-2.1*s,.7,.8),19)
    with E([44,45,46,47,48,49,50,51,52],'Reg / uneven centre fringe') as ed:
        ed.pick(46,(-35,210,129)).shift((8.45,-5.28,1.9),43)
        ed.pick(44,(26,222,128)).shift((-4.7,-1.4,4.3),31)
        ed.pick(50,(1,247,133)).shift((7.9,-6.,2.9),32)
        ed.pick(48,(-14,237,129)).shift((1.,3.1,.8),32)
    with E([*range(37,44),53,54,55],'Reg / brow openings') as ed:
        ed.pick(42,(-66,193,110)).shift((-10.73,-1.5,-4.8),47)
        ed.pick(40,(63,192,112)).shift((6.8,1.9,-4.9),41)
    with E(range(56,99),'Reg / small locks') as ed:
        ed.pick(56,(-108,266,55)).shift((-2.,-7.6,2.),34)
        ed.pick(64,(107,271,63)).shift((-1.1,-4.2,1.9),31)
        ed.pick(79,(22,347,-139)).shift((2.,-7.,4.2),40)
        ed.pick(75,(-90,336,-121)).shift((4.2,1.4,5.2),30)
