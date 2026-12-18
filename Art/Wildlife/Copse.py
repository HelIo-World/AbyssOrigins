"""Two very different four-footed silhouettes. Geometry, pigment and joint
origins are authored here. Angles of the crest are posed in WildPose.hlsl."""
from Carve import *

def axes(normal):
    n=unit(normal);u=unit(np.cross(Y,n))
    return np.column_stack((u,np.cross(n,u),n))

from Thorn import piercer

def paws(s):
    for i in range(4):
        side=[-1,1][i%2]
        rear=i>=2
        s.label='%02d '%(i+30)+('Haunch' if rear else 'Shoulder')+(' near' if side>0 else ' far')
        x=side*(.205 if rear else .233);z=-.334 if rear else .34
        a=[(.434,.021,.132),(.328,.01,.139),(.232,.036,.099),(.121,-.024,.071),(.044,-.002,.064),(.019,.014,.059)] if rear else [
           (.47,-.01,.114),(.334,-.024,.106),(.24,-.025,.082),(.157,.002,.069),(.065,.022,.059),(.019,.031,.061)]
        leg=two('baa57d','f7e6bb')
        opt={'code':2+i,'pivot':(x,.373,z)}
        s.ray([(x,h,z+off,r,r*(1.12 if j<2 else 1.0)) for j,(h,off,r) in enumerate(a)],
              leg,n=18,k=3,**opt)
        size=.376
        for toe in (-1,0,1):
            u=x+toe*.115*size
            f=z+(.18-.032*abs(toe))*size
            s.ray([(u,.034*size,f-.082*size,.055*size,.028*size),
                (u,.066*size,f-.032*size,.08*size,.064*size),
                (u,.057*size,f+.042*size,.072*size,.055*size),
                (u+toe*.018*size,.024*size,f+.099*size,.039*size,.022*size),
                (u+toe*.021*size,.014*size,f+.115*size,.003*size,.004*size)],
                dye('30242a','716057'),n=9,k=2,kind=HORN,**opt)

def bear(s):
    s.label='01 Toasted coat'
    def paint(t,q,p):
        h=p[...,1]+.018*np.sin(17*q-13*t)*np.sin(pi*t)+.007*np.cos(33*q+9*t)*np.sin(pi*t)
        d=.062*np.cos(7*q+9*t)**2*np.sin(pi*t)+.029*np.sin(28*t+2*q)*np.sin(pi*t)
        face=wash('c18947','e7b660',E(.32,.57,h))
        face=wash(face,'ab6242',E(.508,.57,h+d))
        return wash(wash('bda780','fceac3',E(.137,.4,h)),face,E(.328,.385,h))
    s.long([(-.58,.472,.027,.025),(-.53,.456,.164,.174),(-.424,.446,.307,.261),(-.243,.464,.373,.318),
            (.099,.48,.401,.339),(.336,.514,.379,.347),(.542,.531,.267,.252),(.635,.543,.168,.169),(.68,.553,.04,.074)],
            paint,n=39,k=4,power=.92,bias=.099)
    # Short, irregular side locks. The bottom of the muzzle and the ivory
    # teeth should stay the only sharp points on this otherwise soft mammal.
    if not s.far:
        rng=np.random.default_rng(351)
        for side in (1,-1):
            for j in range(24):
                z=-.427+.038*j+.015*sin(j*1.8)
                q=rng.uniform(-.983,-.342)
                w=np.interp(z,[-.43,-.243,.099,.336,.542],[.30,.373,.401,.379,.267])
                pos=v(side*(w*.926*cos(q)),.468+.82*w*sin(q)+z*.083,z)
                aim=v(side*.028,.011+rng.uniform(-.027,.017),-.061)
                s.dart(pos-aim*.71+.051*Y-side*.024*X,pos+aim-.043*Y,.047,.026,
                  grad('e5ba82','fff1c9'),axis=Z,n=6,code=10)
    paws(s)
    s.label='10 Broad muzzle'
    head=dict(code=1,pivot=(0,.515,.308))
    s.long([(.306,.571,.234,.216),(.437,.579,.329,.286),(.565,.576,.293,.244),
           (.697,.564,.242,.205),(.814,.558,.166,.163),(.881,.594,.071,.086),(.889,.601,.008,.024)],
           paint,n=34,k=4,bias=-.104,power=.947,**head)
    for sign in (-1,1):
        s.orb((sign*.095,.605,.812),(.126,.112,.111),dye('cbb48c','fff5dc'),n=20,r=13,power=.91,**head)
        s.orb((sign*.066,.644,.864),(.082,.059,.057),'f5e5bc',n=16,r=11,**head)
        # Tufts at the outer lip and the six curved ivory spurs.
        for i in range(4):
            x=.085+.027*i
            s.dart((sign*x,.571,.874-.014*i),(sign*(x+.028),.511-.018*cos(i*2),.887-.018*i),.027,.021,
                two('e4cfa5','fff4dc'),**head)
        for j,(x,y,z,d,r) in enumerate([(.167,.563,.839,.171,.029),(.13,.413,.688,.103,.021),(.093,.377,.575,.077,.018)]):
            a=v(sign*x,y,z)
            s.ray([(*a,r*.76),(*(a+v(sign*.01,-.022,.002)),r),(*(a+v(sign*d*.28,-d*.54,-.019)),r*.71),
                   (*(a+v(sign*d*.39,-d*.91,-.064)),r*.25),(*(a+v(sign*d*.405,-d,-.086)),.001)],
                   grad('cdb996','fffce0'),n=9,k=2,kind=HORN,**head)
        s.label='11 Eyes'
        frame=axes(v(sign,.31,.88))
        at=v(sign*.238,.664,.668)
        eye=dict(code=9,pivot=at,aux=sign)
        s.orb(at,(.07,.043,.032),dye('805035','633728'),basis=frame,kind=SKIN,**eye)
        s.orb(at+frame[:,2]*.024,(.049,.024,.016),dye('43312d','211c22'),basis=frame,kind=EYE,n=14,r=10,**eye)
        s.orb(at+frame@v(.012,.012,.041),(.009,.006,.005),'fff3cc',basis=frame,kind=LAMP,n=7,r=5,**eye)
        s.ray([(*(at+frame@v(-sign*.055,.014,.006)),.002),(*(at+frame@v(.002,.047,.015)),.008),
               (*(at+frame@v(sign*.069,.026,.009)),.002)],'7a402f',n=7,axis=Y,**head)
        s.orb((sign*.282,.66,.447),(.049,.052,.064),dye('6e452e','b67945'),n=12,**head)
        if not s.far:
            for i in range(4):
                s.orb((sign*(.205+i*.012),.54+.013*sin(i*2),.763-i*.021),(.005,.006,.006),'855039',n=6,r=4,**head)
        s.label='10 Broad muzzle'
    s.long([(.846,.68,.052,.041),(.889,.678,.095,.063),(.935,.68,.072,.046),(.944,.68,.042,.024)],
           dye('432d25','63402c'),n=22,k=3,bias=.51,power=.81,kind=SKIN,**head)
    for sign in (-1,1):
        s.orb((.042*sign,.687,.937),(.014,.009,.005),'342123',n=9,r=5,kind=INK,**head)
    s.ray([(0,.646,.919,.004),(0,.595,.892,.004),(0,.534,.859,.001)],'765235',n=5,**head)
    s.label='14 Vine tail'
    tail=dict(code=6,pivot=(0,.381,-.479))
    s.ray([(0,.378,-.488,.035),(0,.311,-.622,.022),(.021,.296,-.73,.017),(.023,.415,-.872,.013),
           (.011,.486,-1.034,.011),(-.026,.437,-1.128,.012)],dye('ad6a34','ddac5f'),n=9,k=5,**tail)
    for j in range(4):
        s.dart((-.023,.452,-1.101),(-.045+.013*j,.371-.027*cos(j*2),-1.142-.013*j),.019,.018,grad('bb7a36','edba5e'),**tail)

    # Purple water caps are broad at their skirts, often quite transparent near the tips.
    for i,(x,y,z,r) in enumerate([(0,.762,.39,.157),(-.189,.721,.332,.122),(.187,.728,.35,.135),
         (0,.741,.135,.16),(-.217,.698,.122,.127),(.215,.698,.144,.137),
         (0,.706,-.111,.14),(-.203,.644,-.103,.126),(.219,.658,-.105,.129),
         (0,.672,-.301,.132),(-.176,.622,-.301,.108),(.161,.619,-.326,.119),
         (-.036,.573,-.463,.089),(-.309,.557,.229,.089),(.311,.558,.218,.098)]):
        s.label='20 Water caps'
        root=v(x,y,z)
        normal=unit(v(2.72*x,1.,.62*z-.08))
        opt=dict(code=12,pivot=root,aux=.79*i,kind=GLASS)
        s.ray([(*(root+normal*(d*r)),r*R,r*R*.98) for d,R in [(-.6,.52),(.13,.7),(.37,.61),(.61,.75)]],
                  two('645036','dfbe88'),n=9,**opt)
        def grape(t,q,p):
            line=np.sin(q*3.1+.68*i)
            var=t+.11*line*E(.695,.43,t)
            c=wash('441939','a74488',E(.075,.248,var))
            c=wash(c,'5a1f5b',E(.259,.361,var))
            c=wash(c,'af64bf',E(.591,.926,t))
            return wash(c,'e1a7dd',.72*E(.84,1,t))
        s.ray([(*(root+normal*(d*r)),r*R,r*R*.888) for d,R in [(.24,.37),(.336,.799),(.541,1.016),(.84,.969),(1.31,.783),(1.71,.476),(1.852,.28),(1.907,.04)]],
                    grape,n=21,k=3,**opt)
        frame=unit(np.cross(normal,X));u=unit(np.cross(frame,normal))
        for j in range(3):
            ang=2*pi*j/3.+i*.67
            delta=normal*.64+u*.786*cos(ang)+frame*.786*sin(ang)
            s.orb(root+r*delta,(r*.362,r*.417,r*.347),dye('611448','b865aa'),n=10,r=7,**opt)
        if not s.far:
            s.orb(root+r*(1.623*normal+.305*u-.343*frame),(.083*r,.092*r,.09*r),'e5b1ef',n=10,r=7,**opt)
forms={'Piercer':(piercer,(0,1.375,-.17),4.38),'Bear':(bear,(0,.54,-.084),2.46)}
