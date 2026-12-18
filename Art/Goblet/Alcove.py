"""Mitty's corner. Felt toys, curtains, star strings, spiral star carpet."""
from Nest import *
from Apothecary import volume

def carpet(s):
    s.group='18 Blue velvet and star carpet'
    center=v(-2.526,.024,3.55)
    r=.957
    for k in range(12):
        # Follow the shape of a single tapered spoke of the rotating star.
        t=np.linspace(.0,1.,s.n(14,4))[:,None]
        u=np.linspace(.0,1.,s.n(6,3))[None,:]
        a=(k+u)*TAU/12+.863*(1.-t)**2+.207*np.sin(t*5.19)
        radius=(t+.00022)*r
        y=.012+.003*np.sin(3*a)*np.sin(t*pi)+.0005*np.cos(9*a)
        p=center+point(np.sin(a)*radius,y,np.cos(a)*radius)
        c=hue('995847','cd795a',.31+.43*t) if k%2 else hue('e9d397','d1af74',.33+.49*t)
        s.mesh('Hand-pieced sunburst',p,c,FABRIC)
        if not s.far:
            s.stroke('Piping',p[:,0,:]+UP*.001,.004,'935944',THREAD,4,1,axis=UP)
    s.ellipse('Outer braid',center,.978,.978,.026,'997542',THREAD,(RIGHT,BACK),s.n(52,18),s.n(7,4))
    if not s.far:
        for k in range(28):
            a=k*TAU/28
            x=center+.986*arm(a)
            s.orb('Velvet tab',x,(.071,.017,.054),'cdab65',THREAD,6,4,frame=rot_y(a))

def moon(s,o,a=0.):
    R=rot_y(a)
    t=np.linspace(.001,.999,18)[:,None]*pi
    u=np.linspace(0.,1.,4)[None,:]
    x=-.141*np.sin(t)+.11+u*.071*np.sin(t)**.65+.036*np.sin(t*2)
    y=.129*np.cos(t)+u*.009*np.sin(2*t)
    p=o+point(x,y,.033*np.sin(pi*u)*np.sin(t))@R.T
    s.mesh('Crescent',p,hue('ad8749','f2df82',.42+.46*np.sin(pi*u)),BRONZE)
    s.mesh('Crescent verso',o+point(x,y,-.032*np.sin(pi*u)*np.sin(t))@R.T,'d4ad68',BRONZE,flip=True)

def star(s,p,phase,r):
    t=np.arange(10)*.2*pi
    d=np.where(np.arange(10)%2==0,r,r*.47)
    v0=point(d*np.sin(t),d*np.cos(t),t*0)
    frame=rot_y(phase)
    for k in (-1,1):
        a=np.vstack([v0[None],(v0*.00045+BACK*k*.019)[None]])
        s.mesh('Star charm',a@frame.T+p,hue('d0b473','fff1a2',np.array([[.0],[1.]])),BRONZE,loop=True,flip=(k==-1))
def drapes(s):
    s.group='19 Wishing arch'
    for layer in range(s.n(2,1)):
        for k in (-1,1):
            u=np.linspace(.0,1.,s.n(19,7))[None,:];t=np.linspace(.0,1.,s.n(17,8))[:,None]
            z0=.699+.129*np.sin(t*pi*1.56)-.427*t**4
            z1=1.249+.099*np.cos(t*8.)-.936*t**4
            y=2.625*t+.063*u*t+.029*np.sin(u*31.)*np.exp(-t*6)
            x=-1.666-.477*layer-.103*np.cos(t*7.15)-.049*np.sin(u*24.+3.51*t)
            z=3.55+k*mix(z0,z1,u)
            c=hue('273743','657881',.59+.267*np.sin(u*24.+3.39*t)+.119*np.cos(36*u)-.129*np.cos(t*4))
            p=point(x,y,z)
            s.mesh('Wishing curtains',p,c,FABRIC)
            s.stroke('Edge of velvet',p[:,0],.014,'968571',THREAD,5,1)
            if not s.far:
                s.stroke('Gathered knot',p[5]+RIGHT*.012,.023,'b7a056',THREAD,5,1)
                q=p[5,1]+RIGHT*.029
                s.stroke('Tassel',[q,q-.209*UP+RIGHT*.031],[.021,.049],'bb9667',THREAD,7,1)
    if s.far:return
    for i in range(7):
        z=3.55+(i-3)*.234
        x=-1.95+.127*cos(i)
        y=2.079+.271*sin(1.85*i)**2
        top=v(x,2.697,z);base=v(x+.041,y,z)
        s.stroke('Cotton thread',[top,base],.004,'b5926f',THREAD,4,1)
        s.orb('Rust bead',base+UP*.093,(.019,.026,.019),'99554a',BRONZE,7,4)
        if i==2:moon(s,base-.106*UP-.021*BACK,-1.94)
        elif i%2==0:star(s,base-UP*.092,-1.45+.24*sin(i),.109)
        else:
            s.lathe('Hanging drop',base,[(-.134,.001),(-.075,.036),(-.041,.029),(.01,.008)],'ce9f5b',BRONZE,7)

def doll(s,p,h,c0,c1,angle,style):
    """Sewn by hand, with contrasting bellies, floppy ears, button eyes."""
    k=len(data)
    r=s.n(12,7);g=s.n(8,5)
    shape=.872 if style==1 else .95
    s.orb('Stitched trunk',v(0.,.306,.0),(.325,.337,.272),c0,FABRIC,r,g,power=shape)
    s.orb('Pale belly',v(0.,.296,-.146),(.231,.278,.157),c1,FABRIC,r,g)
    s.orb('Stuffed head',v(0.,.681,-.073),(.338,.311,.321),c0,FABRIC,r,g,power=.914)
    for sign in (-1,1):
        d=v(sign,0.,0.)
        s.orb('Little arm',.288*d+v(0.,.384,-.114),(.137,.183,.134),c0,FABRIC,r,g,
               frame=rot_z(.74*sign)@rot_x(-.54))
        s.orb('Little foot',.238*d+v(0.,.129,-.151),(.153,.119,.177),c0,FABRIC,r,g)
        if style==3:
            q=.282*d+v(.676*.026,.631,-.076)
            s.orb('Soft dropped ear',q,(.126,.232,.139),c0,FABRIC,r,g,
                    frame=rot_z(.31*sign),power=.87)
            s.orb('Velvet accent',q-.091*BACK,(.069,.182,.062),c1,FABRIC,r,g,
                    frame=rot_z(.27*sign))
        elif style!=2:
            q=.222*d+v(0.,.895,-.076)
            rad=(.089,.241,.082) if style==0 else (.139,.128,.088)
            s.orb('Sewn ear',q,rad,c0,FABRIC,r,g,frame=rot_z(-.349*sign))
            s.orb('Inner felt',q-.036*BACK,np.array(rad)*[.694,.733,.831],c1,FABRIC,r,g,frame=rot_z(-.349*sign))
        if s.far:continue
        q=.139*d+v(.0,.729,-.363)
        s.orb('Button eye',q,(.029,.037,.023),'322428',ENAMEL,7,5)
        s.orb('White thread',q+v(-.011,.009,-.019),(.008,.007,.004),'fff1c8',THREAD,5,4)
    s.orb('Muzzle',v(.0,.596,-.363),(.164,.116,.083),c1,FABRIC,r,g)
    s.orb('Snout',v(.0,.631,-.442),(.052,.038,.026),'4e3131',ENAMEL,s.n(9,5),s.n(6,4))
    if not s.far:
        for i in range(11):
            t=.21+i*.264
            a=v(.211*cos(t),.291+.263*sin(t),-.227-.014*sin(3*t))
            b=v(.016*sin(t),-.016*cos(t),.004)
            s.stroke('Saddle stitch',[a-b,a+b],.006,'9b7044',THREAD,3,1)
        s.stroke('Smile',[[-.068,.575,-.44],[.0,.558,-.446],[.067,.573,-.438]],.006,'6e4642',THREAD,4,2)
    transform(data[k:],p,rot_y(angle),[h]*3)

def cot(parts):
    # The curtain entrance and mattress share an axis (shelter 22).
    # Turn both into the notch on the far side of the room so that
    # the hanging stars frame the bed from the living room.
    facing=rot_y(1.572)
    scale=v(.981,1.,.779)
    transform(parts,v(-3.344,0.,3.616)-facing@(v(-2.563,0.,2.232)*scale),facing,scale)

def room(s):
    carpet(s)
    drapes(s)
    s.group='20 Doll corner'
    start=len(data)
    c=v(-2.563,.0,2.232)
    for i in range(5):
        a=i*TAU/5
        p=c+arm(a)*v(.572,0.,.355)
        s.lathe('Low bed foot',p,[(-.021,.051),(.026,.074),(.061,.045),(.27,.082)],'735140',WOOD,8)
    s.orb('Round bed frame',c+.248*UP,(.782,.104,.569),'8f6242',WOOD,s.n(26,12),s.n(8,5),power=.73)
    s.orb('Feather bed',c+.369*UP,(.738,.154,.579),'c7c7aa',FABRIC,s.n(30,14),s.n(12,6),power=.773,ruffle=.041)
    s.orb('Velvet bolsters',c+v(.031,.511,-.227),(.423,.136,.234),'d2c690',FABRIC,15,8,frame=rot_y(-.197))
    for k in (-1,1):
        q=c+v(.671*k,.18,-.197)
        s.pipe('Bedpost',[(*q,.043),(*(q+UP*1.174),.032),(*(q+UP*1.211),.068),(*(q+UP*1.275),.014)],'88644a',WOOD,9,2)
    for i in range(3):
        doll(s,c+v(.337*(i-1),.456,-.058+.015*sin(i)),[.373,.466,.351][i],
            ['a6795c','aca46d','87574a'][i],['dcb777','f1e3c7','e2ba8d'][i],pi+.29*(1-i),i)
    if not s.far:
        for i in range(20):
            t=i*TAU/20
            tip=c+v(.737*cos(t),.354+.038*sin(t*7),.558*sin(t))
            s.stroke('Ticking seam',[tip,tip+v(-.016*sin(t),.014,.017*cos(t))],.007,'ab9763',THREAD,3,1)
        tail=c+v(.248,.5,.106)
        t=np.linspace(.0,1.,9)[:,None]
        u=np.linspace(-1.,1.,16)[None,:]
        patch=tail+point(.274*u+.026*np.sin(t*3.447),
          .035-.246*soft(.43,.97,t)+.014*np.sin(u*11+t*1.4),.456*t+.038*np.sin(t*pi)+.019*np.cos(u*9.79+t))
        s.mesh('Rose blanket',patch,hue('814c47','bf8074',.48+.24*np.sin(u*11.+t*1.4)+.147*t),FABRIC)
        s.stroke('Braid on the blanket',patch[-1],.009,'e4bc7f',THREAD,5,1,axis=UP)
    cot(data[start:])
    # Two rings of toys leave a clear path down the middle of the rug.
    for i,(x,z,h,angle) in enumerate([(-2.,4.826,.507,-.513),(-2.56,4.77,.692,-.69),
              (-3.14,4.763,.548,-.981),(-2.489,2.52,.551,-2.46),(-2.994,2.653,.388,-1.815),
              (-2.857,4.335,.348,-.828),(-2.226,2.775,.264,-2.71)]):
        doll(s,v(x,.021,z),h,['90694c','b09766','746953','78504c','94724e'][i%5],
             ['cfb482','e7d7a9','bdb190','debf9b','d7b6a1'][i%5],angle,[3,1,2,1,0,3,2][i])
    s.orb('Little skep',v(-1.859,.165,4.607),(.289,.172,.266),'87764b',THREAD,12,7)
    # Pearl lantern and books on a low dry stool.
    p=v(-2.695,.044,3.015)
    s.lathe('Egg lamp',p,[(0.,.091),(.059,.082),(.069,.068),(.113,.052)],'80633c',BRONZE,10)
    s.orb('Light in an egg',p+UP*.143,(.077,.093,.077),'7ee7b5',LIGHT,14,9)
    if s.far:return
    for i in range(6):
        volume(s,v(-2.558,.017+.061*i,1.827),.059,.328,.247,i,turn=sin(i)*.195,flat=True)
    for i in range(7):
        r=.083+.046*sin(i)**2
        p=v(-2.175+.194*i*.29,r+.031,4.565+.059*sin(i*3))
        s.orb('Moss ball',p,(r,r,r),['7b8e48','ad7949','c4a56d'][i%3],MOSS,9,6,ruffle=.055)
