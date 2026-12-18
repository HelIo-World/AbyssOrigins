"""Fixtures for the three inhabited cells of the shelter.
Keep the middle of each passage open at player, ear and camera heights."""
from Nest import *
from Alcove import moon,star
from Apothecary import bottle,volume

def weave(s,org,r,height,n,tint):
    for sign in (-1.,1.):
        t=np.linspace(.0,1.,6)
        for j in range(n):
            angle=j*TAU/n+1.16*t*sign
            p=org+point(r*np.sin(angle),height*t,r*np.cos(angle))
            s.stroke('Split willow',p,.006,tint,THREAD,4,1)
    for t in (0.,1.):
        s.ellipse('Braided rim',org+UP*t*height,r,r,.009,'9e8959',THREAD,(RIGHT,BACK),12,4)

def trinkets(s):
    s.group='26 Case fittings'
    # Ebony whistles hang from a pair of aging rails. Flat metal plates
    # cover the joints of the rough timber case and cold-glazed urns.
    for k in (0,1):
        z=1.161+.612*k
        s.timber('Walnut cheek',(-1.095,1.418,z),(.089,.811,.049),'5c3f2d',WOOD,bevel=.011)
        for y in (1.044,1.597,1.716):
            s.orb('Pin',v(-1.049,y,z),(.012,.018,.018),'a4834a',BRONZE,7,5)
    for j in range(5):
        z=1.213+.119*j
        for k in (-1.,1.):
            s.ellipse('Keeper',v(-1.043,1.662,z+k*.02),.049,.039,.008,'5e472f',THREAD,
                (RIGHT,UP),13,4)
        p=v(-.986,1.416-.069*sin(j*3.491),z)
        s.ellipse('Moon disc',p,.018,.019,.003,'af965d',BRONZE,(BACK,UP),10,4)
        s.timber('Bevel',p-.046*UP,(.011,.009,.058),'968255',BRONZE,bevel=.003)
    s.timber('Trinket latch',(-.986,1.159,1.414),(.021,.056,.043),'97764a',BRONZE,bevel=.008)
    s.ellipse('Heirloom ring',v(-.976,1.132,1.414),.021,.025,.006,'cca963',BRONZE,(BACK,UP),12,4)
    for k in (-1.,1.):
        p=v(-1.082,.974,1.444+.274*k)
        s.stroke('Shelf bracket',[p+.026*RIGHT,p-.114*RIGHT-.104*UP,p-.22*RIGHT-.106*UP],
            [.032,.04,.047],'513a29',WOOD,6,1)
    # A little brass cap and a star on each leather tie.
    for j in range(3):
        p=v(.719,.324,.814+j*.163)
        s.ellipse('Pack buckle',p,.039,.057,.007,'95734a',BRONZE,(BACK,UP),10,4)
        s.stroke('Pin',[p,p+BACK*.039],.005,'b79452',BRONZE,4,1)
    # Braided base of a fruit basket in the medicine wall.
    from Hollow import wall_z
    for x,y,r in ((-1.446,1.011,.119),(-.51,1.218,.136),(.329,2.223,.126),(1.187,1.943,.104)):
        p=v(x,y-.19,wall_z(x,y)+.04)
        weave(s,p,r,.09,8,'82643b')
    s.group='27 Bone fasteners'
    for k in (-1.,1.):
        z=3.55+k*.823
        for h in (.387,.816,1.429):
            from Hollow import side_x
            x=side_x(z,h,-1)+.14
            q=v(x,h,z)
            for j in range(3):
                s.ellipse('Frame tie',q+.016*j*UP,.061,.068,.007,'835f3f',THREAD,(RIGHT,BACK),10,4)
            s.orb('Bronze stud',q+.057*RIGHT,(.018,.022,.022),'846b3d',BRONZE,7,5)

def nestbed(s):
    s.group='28 Cotton canopy'
    from Alcove import cot
    start0=len(data)
    root=v(-2.637,2.772,2.206)
    # A lighter inner canopy behind the blue entrance folds. Four loose
    # corners are held by the little posts, a ring and two side loops.
    s.ellipse('Tester hoop',root,.238,.157,.025,'695940',WOOD,(RIGHT,BACK),s.n(23,10),5)
    s.stroke('Hanger',[root,root+UP*.983],.021,'7e6940',THREAD,5,1)
    for sign in (-1.,1.):
        t=np.linspace(.0,1.,s.n(15,6))[:,None]
        u=np.linspace(-1.,1.,s.n(16,7))[None]
        tie=.276*np.exp(-((t-.741)/.157)**2)
        w=.191+.591*np.sin(t*pi*.639)**.81
        x=root[0]+sign*(w+.133*np.sin(pi*t)+.064*t*np.cos(u*12.-t*3.)-.074*tie)
        # The rear edge reaches farther than the front edge.
        z=root[2]+(.196+.316*t-tie)*u+.092*t*t+.03*np.sin(t*6.37+u)
        y=root[1]-2.39*t+.062*np.sin(11.*u+sign)*t-.191*u*t
        p=point(x,y,z)
        c=hue('4f5f63','9cac9f',.51+.23*np.cos(12*u-.27*t)+.14*np.sin(17*u+t)-.13*t)
        s.mesh('Cot rail drape',p,c,FABRIC)
        s.stroke('Gold edge',p[:,-1],.012,'ab9769',THREAD,s.n(5,4),1)
        if s.far:continue
        row=p[10]+.013*sign*RIGHT
        s.stroke('Curtain braid',row,.019,'ac8753',THREAD,6,1)
    # Behind the pillows, a gathered fall catches cooler green bounce
    # off the egg lamp. Its soft base is wedged beneath the mattress.
    u=np.linspace(-1.,1.,s.n(29,9))[None,:]
    t=np.linspace(.0,1.,s.n(21,9))[:,None]
    span=.17+.779*(1.-(1.-t)**2.31)
    veil=root+point(span*u+.053*t*np.sin(u*17.+t*4.2),
            -2.496*t+.071*u*t+.024*np.cos(u*15.61+.498)*t,
            -.041-.621*np.sin(.497*pi*t)**.95+(.016+.043*t)*np.sin(7.83*u+11.3*t)
            +.17*(u*t)**2+.018*np.cos(31.1*u+1.41*t))
    c=hue('253941','60727a',.424+.196*np.sin(u*23.83+1.44*t)+.158*np.cos(u*7.83+11.3*t)+.17*t)
    s.mesh('Falls of muslin',veil,c,FABRIC)
    if not s.far:
        for sign in (-1,1):
            edge=veil[:,0 if sign<0 else -1]
            s.stroke('Turned selvedge',edge,.014,'8e7356',THREAD,5,1,axis=RIGHT)
            a=root+v(.741*sign,-1.361,-.127)
            s.stroke('Canopy ties',[edge[12],a-.084*UP,a],.011,'97704b',THREAD,6,2)
            s.orb('Tieback',a,(.042,.044,.043),'b48445',BRONZE,8,5)
    # The high crown overlaps the circular rail. Two low scallops
    # return into the corners of the tester on both sides of the bed.
    u=np.linspace(-1.,1.,s.n(33,12))[None,:]
    t=np.linspace(.0,1.,s.n(8,4))[:,None]
    hold=.152+.703*(1.-t)**.802
    weavefield=np.sin(u*22-1.17*t)
    p=root+point(u*hold,-.53*(1.-t)**2*(1.+.23*np.cos(u*6.21))-.036*t,
                   .208-.15*t+.041*weavefield*(1.-t))
    s.mesh('Testers scalloped valance',p,hue('425361','849391',.57+.29*weavefield-.29*t),FABRIC)
    s.stroke('Scalloped hem',p[0]+.008*BACK,.014,'bf9667',THREAD,5,1,axis=BACK)
    if s.far:
        cot(data[start0:])
        return
    p0=root+BACK*.12
    for j in range(9):
        a=j*pi/8.
        p=p0+RIGHT*.694*cos(a)+BACK*.292
        h=2.107+.163*cos(j*.951)
        p[1]=h
        start=mix(p0,p,.34)
        start[1]=root[1]
        s.stroke('Cot thread',[start,p],.005,'b2986b',THREAD,4,1)
        if j in (3,7):moon(s,p-UP*.082,3.51)
        elif j%2==0:star(s,p-.063*UP,pi+.5*cos(j),.066)
        else:s.orb('Glass bead',p,(.033,.051,.033),'698d87',GLASS,8,5)
    cot(data[start0:])
    # Stitches in the curved seams of the welcome rug.
    for j in range(12):
        a=j*TAU/12+.038
        t=np.linspace(.085,.973,24)
        b=a+.863*(1.-t)**2+.207*np.sin(5.19*t)
        points=point(-2.526+.957*t*np.sin(b),.037+.003*np.sin(3*b)*np.sin(t*pi)+.0005*np.cos(9*b),3.55+.957*t*np.cos(b))
        for m in range(0,24,2):
            s.stroke('Embroidery',points[m:m+2],.003,'c1916a' if j%2 else '885446',THREAD,3,1,axis=UP)
def kitchen(s):
    s.group='29 Working surface'
    # Stop the light cast by the hearth reaching below the pot.
    p=v(2.768,.895,4.597)
    for i in range(13):
        a=i*TAU/13
        r=.297+.021*sin(i*2.34)
        point0=p+arm(a)*r+UP*.081
        s.orb('Hot brick',point0,(.076,.054,.067),'6a5745',ROCK,8,5,frame=rot_y(a),power=.47,ruffle=.074)
        b=p+arm(a)*.17+UP*.158
        s.orb('Hearth coal',b,(.047,.028,.039),'aa5432' if i%3 else 'eca451',CANDLE,
            7,5,frame=rot_y(a),power=.63)
    for i in range(8):
        q=v(2.248+.033*i,.972,2.494+.092*sin(i*.374))
        s.stroke('Cut marks',[q,q+v(.073,.0,.089)],.003,'805935',WOOD,3,1,axis=UP)
    # A cut root and leafy tops, far enough back on the board to avoid hands.
    for i in range(3):
        q=v(2.203+.095*i,.997,2.409)
        s.orb('Fresh tuber',q,(.066,.051,.071),['b47535','ac8447','d09556'][i],MOSS,10,6,power=.86)
        for j in range(4):
            a=i*1.417+j*2.39
            s.blade('Herb top',q+UP*.032,q+arm(a)*.111+UP*.116,.029,side(a),
                  '43552a','719143',LEAF,bend=UP*.066,steps=6,cols=3)
    for sign in (-1.,1.):
        z=3.55+sign*1.047
        x=2.735 if sign>0 else 2.558
        for j in range(3):
            p=v(x+(j-1)*.688,.0,z)
            s.timber('Underbench frame',p+.751*UP-.354*sign*BACK,(.672,.161,.039),
                 '684a35',WOOD,bevel=.019)
            s.timber('Drawer pull',p+.752*UP-.386*sign*BACK,(.132,.034,.042),
                 '906846',WOOD,bevel=.01)
            for side0 in (-1.,1.):
                b=p+RIGHT*.052*side0+UP*.751-.408*sign*BACK
                s.orb('Nail',b,(.011,.012,.012),'847148',BRONZE,6,4)
        for i in range(5):
            q=v(x+(i-2)*.374,1.893,z)
            s.stroke('Ladle hook',[q+.013*BACK*sign,q-.118*BACK*sign,q-.117*BACK*sign-.035*UP],
                     [.016,.014,.011],'635340',BRONZE,5,1)
    # Storage crock, strips of dyed cloth drying on the open deck.
    bottle(s,v(3.398,.923,4.573),.451,.133,4)

def make(s):
    nestbed(s)
    if s.far:return
    trinkets(s)
    kitchen(s)
