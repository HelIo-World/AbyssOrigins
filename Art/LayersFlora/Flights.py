"""Small ambient fliers. Local forward +Z, left and right primaries along X.
Every individual bird and insect is instanced from one of these two masters."""
from Bramble import *

BODY=153; PINION=154; STREAMER=155; EYE=156; EMERALD=157; GLASS=158; BANNER=159
materials.extend(['Flank','Flight feathers','Flycatcher tail','Horn and eye','Pearl abdomen',
                  'Outer membrane','Ribbon membrane'])

def feather(s,label,root,tip,halfwidth,axis,camber,shade,light,kind,side=1,weight=0.):
    u=np.linspace(0,1,s.n(6,4))[:,None]
    y=np.linspace(-1.,1.,s.n(4,2))[None,:]
    w=halfwidth*(.038+np.sin(pi*u).clip(0.)**.733*(.911+.155*u))
    centre=mix(root,tip,u)+(np.sin(pi*u)*camber)
    tangent=norm(tip-root)
    rail=norm(axis-tangent*np.dot(axis,tangent))
    fold=.39*UP*camber[1]/max(.013,abs(camber[1]))+.136*tangent
    point=centre[:,None]+rail*(y*w)[...,None]+fold*((1.-abs(y))*w)[...,None]
    pigment=hue(shade,light,.103+.791*soft(.23,1.,u)+.083*np.cos(9.*u+.7*y)-y*.076)
    s.mesh(label,point,pigment,kind,st=curve_uv(u,y),flip=(side<0),weight=weight)
def breast(s):
    # Broad chest flowing into a narrow fork. Forward (+Z) view.
    rings=np.array([(-.347,.033,.044,.044),(-.273,.068,.079,.043),
          (-.141,.111,.108,.018),(.047,.123,.114,.013),(.137,.093,.114,.026),
          (.195,.083,.096,.054),(.247,.044,.039,.059),(.257,.006,.005,.062)])
    core=spline(rings,s.n(2,1))
    z,r,h,d=[c[:,None] for c in core.T]
    a=np.arange(s.n(16,8))[None,:]*TAU/s.n(16,8)
    p=point(np.sin(a)*r,np.cos(a)*h+d,z)
    dye=hue('2d4258','d7ded5',soft(.27,-.337,np.cos(a)+.18*np.sin(13.*z)))
    s.mesh('From neck to breast',p,dye,BODY,loop=True)
    if not s.far:
        for i in range(12):
            a=TAU*i/12
            head=v(.073*sin(a),.029+.079*cos(a),.154)
            tip=v(.129*sin(a),.017+.12*cos(a),.021+.044*cos(7*i))
            feather(s,'Ruff',head,tip,.042,v(cos(a),-sin(a),0.),
                    .028*v(sin(a),cos(a),0.),'55595b' if cos(a)>.19 else '97999c',
                    '798e9e' if cos(a)>.19 else 'f7efdb',BODY)
    s.orb('Temple',v(0,.089,.198),v(.091,.094,.124),'334651',BODY,s.n(16,8),s.n(9,5),
          paint=lambda p,t,a:hue('e3e4dc','294052',soft(.242,.537,t+.071*np.sin(3*a))))
    bill=np.array([[.271,.049,.038,.056],[.331,.033,.027,.052],[.399,.016,.016,.047],[.424,.003,.008,.028]])
    z,r,h,d=[c[:,None] for c in bill.T]
    a=np.arange(8)[None,:]*TAU/8
    p=point(np.cos(a)*r,np.sin(a)*h+d,z)
    dye=hue('7c4336','d78e4c',.413+.276*np.sin(a)+.13*(z-.277))
    s.mesh('Copper bill',p,dye,EYE,loop=True)
    if s.far:return
    for sideX in [-1,1]:
        pointEye=v(sideX*.079,.114,.247)
        s.orb('Amber iris',pointEye,v(.014,.019,.022),'dcab59',EYE,7,5)
        s.orb('Dark pupil',pointEye+v(sideX*.008,.001,.004),v(.009,.016,.015),'161423',EYE,6,5)
        s.orb('Water point',pointEye+v(sideX*.014,.006,.011),v(.004,.004,.004),'f6ede2',EYE,5,4)
        feather(s,'Cheek',v(.047*sideX,.092,.29),v(.128*sideX,.061,.105),.028,UP,
                v(.032*sideX,-.014,.009),'815048','c97047',BODY)
        feather(s,'Ear mantle',v(sideX*.071,.103,.204),v(sideX*.117,.194,.036),
                .025,v(.483*sideX,.835,.257),v(sideX*.01,.01,-.015),'55454d','96715d',BODY)

def windbird(s):
    s.group='01 Throat'
    breast(s)
    for facing in [-1,1]:
        s.group='02 Port' if facing<0 else '03 Starboard'
        def local(x,y,z):return v(facing*x,y,z)
        span=np.array([[.049,.028,.107,-.16],[.13,.057,.137,-.175],[.298,.112,.163,-.174],
                       [.474,.164,.158,-.15],[.633,.116,.079,-.126],[.766,.09,-.014,-.141],
                       [.869,.113,-.122,-.151]])
        core=spline(span,s.n(2,1))
        x,y,lead,trail=[c[:,None] for c in core.T]
        t=np.array([0.,.078,.16,.267,.421,.732,1.])[None,:] if not s.far else np.array([0.,.116,.39,1.])[None,:]
        z=mix(lead,trail,t)
        b=.043*np.sin(pi*t)**.729
        p=point(facing*x,y+b,z)
        dye=hue('324460','919ca7',.23+.22*np.sin(9.6*x-.82)+.392*t+.094*np.cos(47.*x))
        bar=soft(.0,.09,t)*soft(.28,.13,t)*soft(.088,.31,x)
        dye=mix(dye,col('e4c18a'),bar[...,None])
        s.mesh('Bent wing',p,dye,PINION,st=curve_uv(x,t),flip=facing>0)
        # The underside joins along the same leading and trailing profiles.
        # Allow room for the upper arm between its two layers.
        bottom=p.copy()
        thick=(.013+.108*soft(.926,.118,x))*np.sin(t*pi)**.481
        bottom[:,:,1]-=thick
        base=hue('344963','899eaf',.241+.773*soft(.27,.896,x)+.096*np.cos(x*56.))
        lower=mix(base,col('bcac93'),bar[...,None]*.684)
        s.mesh('Lower vane',bottom,lower,PINION,st=curve_uv(x,t),flip=facing<0)
        first=len(data)
        # Separate long primary tips with a warm, pale bar on the upper edge.
        m=s.n(10,6)
        for j in range(m):
            f=j/(m-1)
            start=local(.643-.534*f,.129-.074*f,.075-.064*f)
            tip=local(.947-.707*f,.153-.116*f+.029*cos(pi*f*2.),
                      -.237-.167*sin(f*2.32)-.021*sin(j*1.91))
            half=.076 if not s.far else .094
            feather(s,'Splayed primary',start,tip,half,
                  local(1.,.056,.246),local(.036,-.024,.013),
                  '415166','b59984' if j<3 and not s.far else '80929f',PINION,side=facing)
        if not s.far:
            for j in range(7):
                f=j/6
                start=local(.109+.502*f,.095+.073*sin(2.549*f),.116-.041*f)
                tip=local(.223+.561*f,.079+.051*sin(3.789*f),-.212+.027*cos(j*2.541))
                feather(s,'Overlapping covert',start,tip,.059,
                        local(1.,.081,.116),local(.023,.053,.021),'40536b','89a9b8',PINION,side=facing)
        # Bury the roots of each feather beneath the leading layer.
        for part in data[first:]:
            pts=space(part)
            u=abs(pts[:,0])
            y=np.interp(u,span[:,0],span[:,1])
            za=np.interp(u,span[:,0],span[:,2])
            zb=np.interp(u,span[:,0],span[:,3])
            t=np.clip((za-pts[:,2])/(za-zb),0.,1.)
            y+=.043*np.sin(pi*t)**.729
            lenPos=part['uv'][:,0]
            above=part['name'].endswith('covert')
            if above:
                pts[:,1]=mix(y-.016,pts[:,1]+.029,soft(.064,.314,lenPos))
            else:
                pts[:,1]=mix(y-.012,pts[:,1],soft(.231,.864,lenPos))
            part['p']=native(pts)
        s.group='04 Fork'
        feather(s,'Ribbon',local(.011,.055,-.241),local(.191,.11,-.893),.054,
                RIGHT,local(.041,-.067,-.016),'283543','a7957b',STREAMER)
        feather(s,'Tail cover',local(.016,.042,-.168),local(.181,.131,-.542),.079,
                RIGHT,local(.051,-.024,-.018),'354657','637897',STREAMER)
    feather(s,'Central tail',v(0,.082,-.163),v(0,.035,-.546),.091,
            RIGHT,v(.012,-.027,.023),'576472','aaa9aa',STREAMER)

def moth(s):
    s.group='01 Leaf body'
    profile=np.array([(-.073,.001,-.012),(-.054,.009,-.005),(-.037,.007,.001),(-.026,.011,.004),
             (-.012,.006,.006),(.011,.013,.004),(.024,.009,.002),(.039,.007,.001),(.043,.002,.0)])
    z,r,h=[a[:,None] for a in profile.T]
    b=np.arange(s.n(9,5))[None,:]*TAU/s.n(9,5)
    p=point(np.sin(b)*r,np.cos(b)*r+h,z)
    pigment=hue('41663a','9fcb78',.427+.269*np.cos(b)+.248*np.cos(z*276.))
    s.mesh('Segmented thorax',p,pigment,EMERALD,loop=True)
    for d in [-1,1]:
        if not s.far:
            s.orb('Gold compound eye',v(.0068*d,.003,.035),[.0061,.0062,.0084],'fab55b',EYE,6,4)
            s.stroke('Antenna',np.array([[.006*d,.003,.034],[.011*d,.013,.051],[.017*d,.022,.054]]),
                     [.0019,.001,.0006],'476646',EMERALD,4,1)
            for j in range(3):
                s.stroke('Folded leg',np.array([[.006*d,.004,.013-.009*j],[.016*d,-.006,.011-.015*j],[.023*d,-.016,.006-.024*j]]),
                         [.0019,.0015,.0004],'395642',EMERALD,3,1)
        s.group='02 Port vanes' if d<0 else '03 Starboard vanes'
        for j in range(2):
            a=np.linspace(0,1,s.n(9,5))[:,None]
            u=np.linspace(-1,1,s.n(5,3))[None,:]
            w=(.021-.004*j)*(.033+np.sin(pi*a)**.593*(.61+.736*a))
            tip=.003+(.117-.029*j)*a
            x=d*(tip+.13*u*w)
            z=.014-.019*j+(.044-.101*j)*a+.016*a*(1.-a)+u*w
            y=.003+.007*np.sin(a*pi)+.005*a*a+.239*abs(u)*w
            colours=hue('2c8a68','cae198',.471+.422*a-.261*abs(u)+.124*np.cos(a*14.))
            if j==1:colours=hue('548d87','deb874',.377+.442*a-.217*abs(u))
            s.mesh('Leaf-wing',point(x,y,z),colours,BANNER if j else GLASS,
                   st=curve_uv(u,a),flip=d<0)
