"""Round shelves and copper cookware, based on shelter_22 and the reverse
shot of the same galley. Handle and lid loops are open in close-ups."""
from Nest import *

def pan(s,w,k,i):
    # The angle as well as the gauge changes from skillet to ladle.
    level=UP*(-.273-.067*sin(i*5.17+k*1.86)**2)
    outward=FRONT*k
    tilt=.093*cos(2.16*i+k)
    R=rot_z(tilt)@rot_x(-k*pi*.5)
    r=.123+.019*sin(i*3.94-1.128*k)
    p=w+level+RIGHT*tilt*.193-outward*.011
    s.ellipse('Hanger eye',w-.042*UP,.025,.046,.007,'755538',BRONZE,(RIGHT,UP),11,4)
    s.stroke('Riveted handle',[w-.077*UP,w-.112*UP+RIGHT*tilt*.04,p+UP*(.77*r)-outward*.028],
             [.016,.023,.018],'4f4434',BRONZE,7,2,axis=BACK)
    s.orb('Ebon grip',w-.124*UP+RIGHT*tilt*.057,(.018,.053,.019),
          '755333',WOOD,8,5,frame=rot_z(.579*tilt))
    t=np.array([(-.407,.018),(-.401,.59),(-.311,.799),(-.128,.919),(.062,.986),(.194,1.036),
       (.223,.984),(.211,.941),(.003,.886),(-.132,.83),(-.236,.623),(-.263,.128),(-.262,.006)])
    if i==0:t[:,0]*=1.24
    elif i==2:t[:,0]*=.716
    else:t[:,0]*=1.55
    q=s.lathe('Hand wrought pan',p,t*r,'88593a',BRONZE,19,frame=R)
    # Staining in the bowl, pale turned lip.
    F=space(q)-p
    rr=magnitude(F-(F@outward)[:,None]*outward)/r
    shade=['70462c','856035','755d3d'][(i//2+k)%3]
    set_look(q,hue('3b332c',shade,soft(.519,.938,rr)))
    for j in (5,8):
        s.ellipse('Edge of copper',p+R[:,1]*t[j,0]*r,t[j,1]*r,t[j,1]*r,.004,
              'ba8250' if j==5 else '8a5737',BRONZE,(R[:,0],R[:,2]),19,4)
    for j in (-1.,1.):
        s.orb('Stud',p+UP*(.766*r)+RIGHT*(.017*j)-outward*.013,(.009,.008,.007),'a78c5c',BRONZE,7,4)

def dish(s,p,i):
    if i==2:p=p+BACK*.047-.002*RIGHT
    frame=rot_y(.447*i)
    v0=np.array([(.0,.043),(.012,.049),(.023,.046),(.037,.056),(.072,.088),(.097,.099),
       (.108,.098),(.111,.104),(.116,.095),(.112,.089),(.075,.079),(.041,.043),(.032,.004)])
    if i==1:v0[:,0]*=1.24
    if i==2:v0[:,1]*=.861
    c=['9e774d','658172','a96b50'][i]
    ob=s.lathe('Mixing dish',p,v0,c,ENAMEL,s.n(22,8),frame=frame)
    palette_y(ob,col(c)*.57,col(c)*1.028,p[1]+.01,p[1]+.083)
    if s.far:return
    x=v0[-5,1]
    for j in (4,7,9):
        y,r=v0[j]
        s.ellipse('Pottery rim',p+UP*y,r,r,.003,'c3975d' if j!=9 else 'bba977',ENAMEL,(RIGHT,BACK),23,4)
    if i==1:
        for j in range(7):
            a=TAU*j/7.
            q=p+UP*.107+arm(a)*.041
            s.orb('Dried berry',q,(.027,.025,.026),'7b4232' if j%3 else 'a75837',MOSS,8,5,ruffle=.058)
        return
    a=np.linspace(.0,TAU,36,endpoint=False)
    y=v0[4,0]+.012+.007*np.sin(6.*a)
    r=np.interp(y,v0[:8,0],v0[:8,1])+.001
    s.stroke('Wave glaze',p+UP*y[:,None]+point(np.sin(a)*r,.0,np.cos(a)*r),.0038,
             '623e2b' if i==0 else 'd1ac79',ENAMEL,4,1,True,axis=UP)

def service(s):
    if s.far:return
    s.group='31 Hearth'
    p=v(2.768,1.073,4.597)
    for k in (-1,1):
        q=p+RIGHT*.215*k+UP*.158
        s.orb('Bent keeper',q,(.029,.042,.017),'514031',BRONZE,9,5)
        s.orb('Brass rivet',q-.018*BACK,(.015,.018,.009),'ab7546',BRONZE,9,5)
    s.orb('Lid knob',p+UP*.299,(.037,.036,.037),'513a2c',WOOD,10,6)
    for h,r,c in ((.034,.179,'4a3727'),(.188,.207,'b67948'),(.228,.163,'443328'),(.247,.151,'b9844e')):
        s.ellipse('Copper bands',p+UP*h,r,r,.006,c,BRONZE,(RIGHT,BACK),29,5)
    q=p+v(.316,.265,.0)
    axis=norm(v(.044,.081,0.))
    cross=norm(np.cross(axis,BACK))
    s.ellipse('Teapot lip',q,.037,.037,.006,'b37e51',BRONZE,(cross,BACK),12,4)
    s.orb('Inner spout',q-.013*axis,(.032,.011,.032),'292326',BARK,11,5,frame=rot_z(-.526))
    for k in (-1.,1.):
        z=3.55+k*1.047
        x=2.735 if k>0 else 2.558
        # The worktop has two staggered planks, exposed front edge, timber
        # legs and a darker plinth. Keep the aisle wider than 0.95 metres.
        for j in range(3):
            q0=v(x+(j-1)*.686,.0,z-.302*k)
            u=q0+v(.0,.689,-.069*k)
            s.timber('Drawer rail',u,(.698,.039,.042),'59412e',WOOD,bevel=.006)
            s.timber('Skirting',q0+UP*.087,(.712,.145,.122),'594a36',WOOD,bevel=.02)
            if j==0:continue
            y=q0+RIGHT*(-.342)
            s.pipe('Counter stay',[(*y,.053),(*(y+UP*.27),.06),(*(y+UP*.67),.043)],
                 '574936',WOOD,6,1,axis=BACK,rough=.076,power=.516)
        for j in (-1,1):
            q=v(x+j*1.007,.006,z-.294*k)
            s.pipe('Turned leg',[(*q,.068),(*(q+.121*UP),.073),(*(q+.19*UP),.051),
              (*(q+.741*UP),.062),(*(q+.856*UP),.073)],'664a2f',WOOD,10,1,axis=BACK,rough=.053,power=.572)
            s.ellipse('Iron hoop',q+.759*UP,.069,.069,.007,'3c342a',BRONZE,(RIGHT,BACK),11,4)
            s.orb('Burnished pin',q+UP*.722-.063*k*BACK,(.019,.018,.017),'977746',BRONZE,7,4)
        for j in range(2):
            q=v(x,.919,z+(.11-.24*j)*k)
            s.stroke('Joint',[q-1.031*RIGHT,q+1.025*RIGHT],.0026,'574634',WOOD,3,1)
        q=v(x,1.903,z+.127*k)
        s.timber('Cupboard rail',q-.228*k*BACK,(2.217,.061,.038),'815f3d',WOOD,bevel=.01)
        # Deliberately staggered dry-goods bundles hang from the shelf end.
        a=q+.966*RIGHT-.229*k*BACK
        for j in range(3):
            x0=a+v(.038*(j-1),-.103-.061*j,.026*cos(j*2.15))
            s.stroke('Vegetable tie',[a,x0],.004,'a99559',THREAD,4,1)
            for i in range(5):
                c=arm(2.399*i)*.033
                s.orb('Desiccated bulb',x0+c,(.033,.043,.034),'bca174' if i%3 else 'a37d58',
                       BARK,7,5,frame=rot_z(.59*sin(2.1*i)),ruffle=.051)
    # Kindling and a small pail beside the hearth.
    p=v(1.414,.012,4.283)
    s.lathe('Water pail',p,[(0.,.134),(.038,.139),(.285,.164),(.309,.162),(.308,.144),(.063,.126),(.05,.002)],'695032',WOOD,15)
    for y in (.036,.254,.286):
        radius=.132+.112*y
        s.ellipse('Bound rim',p+UP*y,radius,radius,.011,'62523b',BRONZE,(RIGHT,BACK),13,4)
    s.lathe('Water',p,[(.208,.144),(.211,.142),(.211,.002)],'467373',GLASS,14)
    s.ellipse('Pail handle',p+.284*UP,.151,.193,.009,'503e2c',BRONZE,(RIGHT,UP),17,4,(0.,pi))

