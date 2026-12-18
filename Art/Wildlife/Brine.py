"""Two depths of water. The fishes surface through the same waves the
renderer uses, so that only a back, cheek or exposed fin breaks the reflection."""
from Carve import *
def demon(s):
    s.label='01 Pearl and lapis'
    def skin(t,q,p):
        a=np.sin(q)+.073*np.cos(21*p[...,2])
        flank=wash('d0ddc7','589697',E(-.68,.11,a))
        flank=wash(flank,'316886',E(.19,.73,a))
        return wash(flank,'bd635f',.87*E(.834,.972,a))
    model=dict(code=20,kind=WET)
    s.long([(-.533,.018,.003,.008),(-.476,.014,.035,.044),(-.369,.003,.044,.066),
        (-.266,-.008,.073,.093),(-.122,-.008,.106,.144),(.053,-.004,.116,.157),
        (.159,.016,.112,.138),(.244,.013,.093,.104),(.299,.049,.066,.045),
        (.356,.084,.036,.021),(.449,.124,.001,.003)],skin,n=21,k=3,**model)
    s.long([(.11,-.046,.084,.048),(.198,-.046,.088,.055),(.29,-.069,.062,.017),(.351,-.048,.003,.004)],dye('9da997','c7dabe'),n=16,**model)
    s.long([(.201,-.031,.093,.024),(.264,-.02,.064,.019),(.338,.002,.015,.021)],'41252d',n=12,code=20,kind=INK)
    for side in (-1,1):
        s.label='03 Gill shields'
        s.orb((side*.086,.034,.181),(.037,.083,.101),dye('607b83','6197a5'),n=14,**model)
        s.orb((side*.117,.043,.202),(.018,.035,.035),'24313a',n=12,kind=INK,code=20)
        s.orb((side*.129,.043,.202),(.012,.028,.028),'ffee82',n=14,kind=EYE,code=20)
        s.orb((side*.14,.043,.205),(.006,.014,.016),'1b1422',n=10,kind=EYE,code=20)
        s.ray([(side*.098,.082,.083,.004),(side*.119,.023,.089,.005),(side*.113,-.047,.114,.002)],'365163',axis=Z,n=5,code=20)
        for j in range(5):
            x=side*(.076-.006*j)
            z=.213+j*.021
            s.dart((x,.01,z),(x,-.029,z+.004),.006,.005,'f6e9cb',n=5,code=20,kind=HORN)
        s.label='05 Fins'
        s.ray([(side*.073,-.037,.094,.047,.008),(side*.142,-.056,.042,.062,.013),
               (side*.189,-.083,-.076,.051,.01),(side*.233,-.109,-.215,.023,.009),
               (side*.254,-.107,-.269,.002,.002)],two('285376','bfd8b5'),axis=Z,n=10,k=4,
               code=21,aux=side,kind=FIN)
        for j in range(3):
            z=-.224-j*.061
            s.dart((side*.026,-.085+j*.013,z),(side*.064,-.121+j*.017,z-.089),
                   .018,.008,grad('597580','b4bc85'),code=20,kind=FIN)
    for i,(d,y) in enumerate([(.05,.126),(-.051,.127),(-.153,.096)]):
        s.ray([(0,y,d,.044,.01),(0,y+.047,d-.056,.059,.012),(0,y+.078,d-.108,.036,.009),
            (0,y+.124-.017*i,d-.159,.001,.002)],two('204061','9fc2c1'),axis=Z,n=9,code=20,kind=FIN)
    s.label='06 Scissor tail'
    for side in (-1,1):
        s.ray([(0,.017,-.462,.047,.014),(0,.008+side*.062,-.524,.057,.013),
               (0,.014+side*.119,-.598,.052,.009),(0,.025+side*.194,-.644,.022,.004),
               (0,.029+side*.232,-.649,.001,.001)],dye('345780','c8ceb1'),axis=Y,n=8,k=3,code=20,kind=FIN)
def hama(s):
    s.label='01 Bell'
    s.orb((0,.022,.167),(.326,.305,.327),dye('465b7d','bcd4de'),n=29,r=21,code=22,kind=WET)
    s.long([(.306,.041,.068,.061),(.422,.008,.153,.177),(.495,.016,.123,.141),(.537,.01,.087,.092),
            (.55,.017,.043,.053)],dye('7b708d','ced9c5'),n=20,code=22,kind=SKIN)
    for side in (-1,1):
        a=unit(v(.755*side,.344,.68))
        frame=np.column_stack((unit(np.cross(Y,a)),np.cross(a,unit(np.cross(Y,a))),a))
        pivot=v(.217*side,.114,.339)
        s.orb(pivot,(.102,.073,.042),'334461',basis=frame,kind=SKIN,code=22)
        s.orb(pivot+a*.012,(.083,.056,.043),dye('9786a9','efe1a3'),n=16,r=10,basis=frame,kind=GLASS,code=22)
        for k in range(5):
            start=v(.241*side,-.131,.311)+v(.027*side,.026,-.051)*k
            s.orb(start,(.034,.033,.031),dye('55769b','a1dfdb'),n=8,r=7,kind=FIN,code=22)
    s.label='03 Mouth rays'
    for j in range(8):
        a=pi*j*.25
        p=v(.053*cos(a),.053*sin(a)+.013,.49)
        q=p+v(.047*cos(a),.037*sin(a),.181+.067*sin(j*3.218))
        s.ray([(*p,.013),(*(.5*(p+q)+.026*Y),.007),(*q,.002)],grad('e4d7e2','9adad8'),n=6,k=3,code=23,kind=FIN,aux=j)
    s.label='05 Mantle rings'
    for j in range(10):
        t=j/9
        a=v(0,.001-.132*sin(t*pi)+.051*t,-.03-.637*t)
        r=.173-.049*t+.062*t*t
        s.orb(a,(r,r,.113),dye('634d71','b4c9d7'),n=16,r=10,code=22,kind=WET)
        for i in range(9 if j>=6 else 4):
            ang=i*(2*pi/9) if j>=6 else i*1.153+2.02
            r0=v(cos(ang),sin(ang),0)
            start=a+r0*r*.73
            tip=start+r0*(.141+.048*t+.03*sin(j*74+i*3))-v(0,0,.117)
            s.ray([(*start,.033),(*(start*.41+tip*.59),.042 if j>5 else .029),
                   (*(start*.236+tip*.764),.024),(*tip,.002)],two('529f9f','cfebcc'),n=7,k=2,code=22,kind=GLASS)
            if j>=7:s.orb(tip-(tip-start)*.25,(.023,.024,.021),'a5ffe9',n=7,r=5,kind=LAMP,code=22)
forms={'Demon':(demon,(0,0,-.103),1.31),'Hama':(hama,(0,0,-.023),1.89)}
