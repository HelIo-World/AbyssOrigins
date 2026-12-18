"""The shaft, crosswinds and flower beds. Rest pose has +Z forward.
Pinions keep a leading spar, an elbow and a loose row of split primaries."""
from Carve import *
def hammer(s):
    s.label='01 Breast and rump'
    def chest(t,q,p):
        h=p[...,1]+.014*np.sin(14*q+21*t)
        return wash(wash('bab1ab','fff1cc',E(-.217,-.067,h)),'775658',E(.054,.124,h))
    s.long([(-.8,-.011,.006,.016),(-.658,-.019,.161,.117),(-.39,-.038,.248,.198),
            (-.101,-.049,.319,.277),(.184,-.004,.341,.312),(.397,.013,.293,.267),
            (.572,.051,.206,.206),(.649,.08,.051,.051)],chest,n=28,k=3)
    for j in range(21):
        q=2*pi*j/21
        if sin(q)>.5:continue
        h=v(.213*cos(q),.053+.185*sin(q),.483)
        turn=v(.104*cos(q),.131*sin(q),-.246-.067*sin(2.3*j))
        s.dart(h-Z*.017,h+turn,.068,.057,two('aa9184','f7e2c5'),axis=v(sin(q),-cos(q),0),kind=DOWN)
    s.label='02 Hammer'
    s.orb((0,.14,.442),(.307,.297,.302),dye('977960','eac89f'),n=24,r=16)
    s.long([(.198,.258,.09,.106),(.308,.284,.201,.168),(.541,.248,.25,.181),
            (.698,.204,.221,.163),(.788,.129,.141,.136),(.852,.051,.091,.084),
            (.871,-.042,.025,.033),(.866,-.071,.004,.01)],
            lambda t,q,p:wash(wash('804533','d77437',E(-.43,.36,np.sin(q))),'efae54',E(.44,.78,t)),n=28,k=4,power=.78,kind=HORN)
    s.long([(.444,.043,.201,.069),(.662,.018,.182,.073),(.753,.019,.123,.043),
            (.816,-.016,.037,.034),(.809,-.086,.006,.007)],dye('40292a','684031'),n=16,kind=HORN)
    for side in (-1,1):
        s.ray([(side*.056,.423,.256,.007),(side*.119,.441,.38,.034),
               (side*.138,.404,.529,.028),(side*.109,.35,.63,.018),(side*.061,.292,.731,.002)],
               '67392f',n=8,kind=SKIN)
        s.ray([(side*.149,.369,.313,.009),(side*.19,.365,.461,.026),
               (side*.201,.339,.554,.021),(side*.185,.297,.621,.003)],'89442e',n=8,kind=HORN)
        s.orb((side*.201,.094,.629),(.101,.121,.11),'523023',n=20,r=10)
        s.orb((side*.234,.101,.655),(.067,.071,.075),'f2be46',n=16,r=11,kind=EYE)
        s.orb((side*.258,.096,.698),(.04,.048,.038),'1d2027',n=12,r=10,kind=EYE)
        s.orb((side*.271,.122,.726),(.014,.014,.014),'fffde3',n=8,r=6,kind=LAMP)
        s.dart((side*.154,.144,.529),(side*.17,.387,.155),.069,.083,grad('b85f37','8b362c'),axis=Z)
        s.label='04 Folded talons'
        s.ray([(side*.133,-.154,-.18,.083),(side*.168,-.239,-.25,.061),(side*.157,-.236,-.401,.029),
            (side*.151,-.246,-.466,.04)],two('ca9356','bd6130'),kind=HORN)
        for k in (-1,0,1):
            x=side*(.164+k*.032)
            s.ray([(x,-.228,-.41,.018),(x,-.269,-.482,.019),(x,-.302,-.461,.014),(x,-.316,-.427,.003)],grad('e29449','392931'),n=6,kind=HORN)
        s.label='10 Leading arc'
        # Four primary coverts over a broad pressure surface.
        def wing(t,q,p):
            a=wash('867064','b17952',E(.14,.42,np.abs(p[...,0])))
            return wash(wash('ddd6c1','655358',E(.15,.79,t)),a,E(-.15,.42,np.cos(q)))
        w=dict(code=31,aux=side,kind=DOWN)
        path=[(.194,.106,.172,.221,.117),(.476,.127,.132,.301,.096),
              (.849,.197,.014,.306,.074),(1.193,.267,.097,.273,.048),
              (1.487,.307,.04,.18,.033),(1.727,.383,-.032,.054,.017),(1.82,.405,-.103,.006,.003)]
        s.ray([(side*x,y,z,r,h) for x,y,z,r,h in path],wing,axis=Z,n=16,k=3,**w)
        for row in range(s.n(3,2)):
            s.label='12 Remiges '+str(row)
            for j in range(15):
                t=j/14
                x=.28+1.335*t
                rise=.09+.245*t
                start=v(side*x,rise+.05*row,.157+.055*cos(t*pi*2)+.064*row)
                length=(.741+.118*sin(t*5.6))*(1.-row*.225)
                tip=v(side*(x+.117+.578*t**3),rise-.069+.211*t**4+.037*row,
                          start[2]-length+.406*t**5)
                if row==2 and j>11:continue
                def feather(t,q,p):
                    lower=wash('635256','bcada4' if row==0 else '8c7e78',.36+.29*t+.17*np.sin(q))
                    upper=wash('6b4640' if row==1 else '975b3f','ac7650' if row==2 else 'ac9390',t)
                    return wash(lower,upper,.89*E(.37,.57,p[...,1]-.063*p[...,2]) if row else 0.)
                m=.41*start+.59*tip+v(-.033*side,.028,-.019)
                s.ray([(*start,.089,.019),(*m,.099-.012*row,.018),(*(tip*.885+m*.115),.051,.012),
                        (*tip,.002,.001)],feather,n=8,k=3,axis=X,**w)
    s.label='17 Fanned rudder'
    for j in range(-5,6):
        a=.145*j
        b=v(.044*j*.48,.01,-.42)
        tip=v(.481*sin(a),.032+.051*cos(a),-1.187+.22*a*a)
        s.dart(b,tip,.085,.021,grad('6e4540','c9b5a4'),arch=(0,.067,0),n=8,code=32,kind=DOWN)
def ribbon(s):
    # Large slow aerial serpent. Folded rays pull an elliptical mantle out to
    # the shoulders. The tail thins through a long asymmetric series of arcs.
    s.label='01 Gliding mantle'
    def scale(t,q,p):
        upper=wash('463542','465057',.247+.36*np.sin(5*q+2*t)+.08*np.cos(25*q))
        lower=wash('341e27','a73a46',E(.412,.843,t))
        lower=wash(lower,'f0dca5',E(.794,.921,t))
        return wash(lower,upper,E(-.107,.093,np.sin(q)))
    s.long([(-5.9,.674,.007,.011),(-5.584,.584,.071,.056),(-4.732,.25,.115,.114),
        (-3.476,.072,.234,.218),(-2.32,.064,.42,.262),(-1.18,.091,.564,.331),
        (-.23,.154,.793,.407),(.664,.216,1.11,.453),(1.702,.307,1.54,.535),
        (2.48,.334,1.728,.573),(2.999,.331,1.57,.47),(3.405,.3,1.114,.386),
        (3.673,.297,.618,.21),(3.76,.285,.048,.073)],scale,n=46,k=5,code=40)
    # Skin folds across the red throat, tapering into the keel.
    for i in range(11):
        t=i/10;z=-.73+2.869*t
        s.ray([(-(.397+.49*t),-.021,z,.04),(-.38,-.188,z+.083,.093),
               (0,-.272,z+.121,.113),(.397,-.187,z+.085,.104),(.393+.52*t,-.021,z,.04)],
               dye('5c2538','a44943'),n=8,k=3,axis=Z,code=40)
    for sign in (-1,1):
        s.label='03 Red keel'
        s.ray([(sign*x,h,z,w,w*.781) for x,h,z,w in [(.038,.59,-5.57,.014),(.108,.235,-4.7,.031),
          (.224,.109,-3.5,.047),(.443,.043,-2.26,.046),(.566,.073,-1.16,.057),(.795,.121,-.225,.063),
          (1.135,.207,.682,.086),(1.551,.26,1.702,.123),(1.77,.226,2.424,.136),
          (1.61,.166,3.013,.151),(1.182,.187,3.384,.148),(.692,.231,3.7,.131),
          (.018,.262,3.794,.121)]],dye('5c2230','d75134'),n=11,k=4,axis=Y,code=40,kind=SKIN)
        s.label='05 Head barbels'
        s.ray([(sign*.498,.519,3.138,.153),(sign*.617,.801,3.154,.079),
                (sign*.74,1.227,3.413,.072),(sign*.807,1.395,3.591,.118),
                (sign*.863,1.468,3.69,.086),(sign*.902,1.512,3.798,.006)],
                two('7d2735','c35336'),n=11,k=3,code=41,kind=SKIN)
        for k in range(2):
            s.dart((sign*.746,1.21+k*.183,3.429),(sign*1.036,1.292+.19*k,3.514),.077,.042,
                   'be4830',code=41,kind=HORN,axis=Z)
        s.label='06 Verdigris patches'
        for j in range(14):
            z=-3.7+j*.497
            w=np.interp(z,[-4,-2.3,-1,.77,1.702,2.48,3.447],[.18,.39,.58,1.157,1.54,1.728,1.103])
            h=np.interp(z,[-4,-2.3,-1,.77,1.702,2.48,3.447],[.272,.317,.439,.687,.842,.907,.631])
            x=w*(.334+.23*sin(j*32))
            s.dart((sign*x,h-.033,z+.122),(sign*(x+.116),h-.027,z-.256),
                 .115*w,.041,grad('384a48','8a955b'),arch=(0,.048,0),code=40,kind=HORN)
    s.label='07 Baleen ruff'
    s.long([(2.36,.197,.279,.181),(2.6,.128,.92,.496),(2.98,.122,1.17,.45),
          (3.33,.091,.857,.346),(3.65,.086,.478,.204),(3.727,.091,.081,.064)],dye('947359','edddab'),n=26,k=3,code=40)
    for i in range(s.n(52,22)):
        a=pi+pi*i/s.n(52,22)
        src=v(1.004*cos(a),.101+.363*sin(a),3.023)
        dest=src+v(.308*cos(a),.294*sin(a)-.044,-.457+.221*sin(42.401*i))
        s.dart(src,dest,.12,.082,two('9d7352','e8daad'),code=40,axis=v(-sin(a),cos(a),0))
    # Narrow red lower lip above the displaced, pale facial fringe.
    s.long([(2.37,-.116,.817,.27),(2.76,-.167,1.191,.283),(3.108,-.111,1.186,.255),
            (3.372,-.064,.911,.211),(3.65,.021,.639,.132),(3.73,.08,.121,.023)],
            dye('eca986','8a3137'),n=29,k=4,code=40)
    for j in range(s.n(24,12)):
        a=pi*(j+.5)/s.n(24,12)
        base=v(1.067*cos(a),-.077-.146*sin(a),3.008+.442*sin(a))
        point=base+v(.311*cos(a),-.18-.155*sin(a),-.297+.105*cos(j*13.481))
        s.dart(base,point,.147,.103,two('bb835b','e8d5ae'),code=40,axis=v(-sin(a),0,cos(a)))
    s.ray([(-1.226,.143,3.335,.03),(-.54,.145,3.658,.067),(0,.143,3.758,.068),(.53,.143,3.658,.074),(1.226,.141,3.337,.02)],'301820',axis=Y,n=10,k=6,kind=INK,code=40)

def mimic(s):
    # Abdomen hovers over the wing roots like an unopened flower. Six
    # articulated legs plus two shorter hooked jaws complete the silhouette.
    s.label='01 Seed case'
    s.long([(-.055,.019,.014,.016),(-.022,.016,.033,.031),
           (.025,.009,.032,.035),(.062,-.003,.023,.024),(.074,-.003,.013,.014)],dye('243329','698641'),n=16,kind=SKIN)
    s.ray([(0,.016,-.038,.021),(0,.039,-.063,.014),(0,.08,-.083,.018),(0,.112,-.064,.028)],two('405632','97ad52'),n=9,code=51)
    s.label='02 Leaf abdomen'
    def cover(t,q,p):
        # Veins are part of the cuticle: a slender raised ridge under
        # the pigment that retracts with the folded wing case.
        vein=E(.912,.995,np.cos(23*t+1.55*np.sin(q)))
        g=wash('487538','94ab54',E(-.93,.97,np.sin(q)))
        return wash(g,'b2cb75',.56*vein)
    def lobed(p,t,q):
        p[...,0]*=.939+.061*np.cos(23*t+1.55*np.sin(q))
        p[...,1]+=.0037*np.cos(23*t+1.55*np.sin(q))*np.sin(q)
        return p
    s.long([(-.139,.115,.011,.024),(-.113,.128,.062,.043),(-.069,.143,.081,.054),
            (-.004,.156,.073,.059),(.039,.152,.061,.049),(.077,.139,.038,.032),
            (.103,.117,.013,.015),(.117,.104,.001,.002)],cover,n=24,k=7,power=.878,bias=-.29,
            move=lobed,code=51,kind=SKIN)
    s.ray([(0,.122,.096,.011),(0,.108,.118,.008),(0,.084,.127,.005),
           (0,.067,.121,.0006)],grad('59823a','e2e4a4'),n=8,k=3,code=51,kind=HORN)
    for side in (-1,1):
        s.label='03 Jewel eyes'
        s.orb((side*.017,.006,.061),(.011,.01,.017),'8e231d',kind=EYE,n=10)
        for i in range(3):
            s.orb((side*.021,.019+i*.004,.07-.017*i),(.0049,.006,.006),'de6242',kind=GLASS,n=7,r=5)
        s.ray([(side*.011,-.003,.071,.007),(side*.027,-.021,.096,.005),
               (side*.013,-.036,.103,.003),(side*.006,-.04,.097,.0004)],grad('4e6030','baa655'),n=7,axis=Y)
        s.label='04 Six legs'
        for j in range(3):
            z=.043-j*.042
            knee=v(side*(.062+j*.009),.019+.02*j,z*1.66)
            tip=v(side*(.072+j*.013),-.112-j*.007,z*2.83)
            bend=.475*tip+.525*knee+v(side*.016,0,-.005)
            opt=dict(code=52,aux=side*(j+1))
            s.ray([(side*.017,-.012,z,.009),(*knee,.008),(*bend,.006),(*tip,.0029),
                   (*(tip-Y*.011-Z*.006),.0047),(*(tip-Y*.015+Z*.007),.0004)],two('285c32','b4c057'),n=7,k=3,**opt)
        s.label='05 Four green wings'
        for j in range(2):
            z=.018*(1-j*2)
            root=v(side*.023,.019,z)
            tip=v(side*(.264-.028*j),.044,z*(5-10*j+1) if j==0 else -.123)
            m1=(tip+root)*.5+v(0,.007,0)
            w=dict(code=53,aux=side*(1+j),kind=WING)
            s.ray([(*root,.007,.0017),(*m1,.024,.0027),(*(.22*m1+.78*tip),.014,.0018),(*tip,.001,.0005)],
                  dye('69a563','e0f699'),n=9,k=4,axis=Z,**w)
            if not s.far:
                s.ray([(*root,.0019),(*(m1+.021*Z),.0012),(*tip,.00023)],'63853e',axis=Z,n=5,k=4,**w)
forms={'Hammer':(hammer,(0,0,-.11),4.93),'Ribbon':(ribbon,(0,.39,-.984),11.6),'Mimic':(mimic,(0,.032,0),.603)}
