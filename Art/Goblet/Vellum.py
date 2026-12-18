"""The entrance bookcase, torn pages, intact buckles and worn navigational
notebooks. Add visual detail at reading distance, without extra draw calls."""
from Nest import *

def spine(s,w,h,d,c,i):
    angle=np.linspace(-1.49,1.49,9)[None,:]
    x=.49*w*np.sin(angle)
    bend=np.cos(angle)
    y=h*np.array([.0,.033,.171,.186,.39,.58,.8,.859,.873,.97,1.])[:,None]
    worn=.348*np.sin(1.78*i+angle)+.149*np.cos(4.671*angle+2.231*y-2.117*i)
    welt=np.maximum.reduce([np.exp(-((y/h-j)/.019)**2) for j in (.171,.873)])
    z=-(.475*d+bend*(.16*w+.0035*welt))
    rgba=hue(col(c)*.694,col(c)*1.24,.47+.34*bend+.112*welt+worn*.749)
    s.mesh('Sewn leather',point(x,y,z),rgba,FABRIC,st=curve_uv(angle,y))
    # Upper and lower collars are thin metallic strips impressed into leather.
    for j,yy in enumerate([.171,.873]):
        c0='ad8854' if i%3 else '8d7144'
        Y=h*yy+np.array([-.0036,.002,.0041])[:,None]
        Z=-(.476*d+bend*(.162*w+.0042))
        C=hue(col(c0)*.741,col(c0)*1.162,.559+.31*np.sin(2.7*angle+3.817*i)+.17*j)
        s.mesh('Faded tooling',point(x,Y,Z),C,BRONZE)
    # Fields with initials, numbered rings or the tiny relic mark.
    center=v(.0,h*(.586+.091*sin(i*3.472)),-.475*d-.165*w-.003)
    fmt=i%5
    if fmt==3:return
    if fmt==2:
        s.ellipse('Seal',center,.013,.016,.0022,'ab7843',BRONZE,(RIGHT,UP),9,3)
        s.stroke('House mark',[center-.006*RIGHT,center+.01*UP,center+.006*RIGHT],.0014,'deb376',BRONZE,3,1)
        return
    side=.67 if fmt!=4 else .74
    wide=w*side
    p=point(np.array([-.5,-.289,.0,.351,.50])[None,:]*wide,h*np.array([-.121,-.083,.071,.115])[:,None],0.)
    p[...,2]=.162*w*(1.-np.sqrt(np.clip(1.-(p[...,0]/(.49*w))**2,0.,1.)))
    textile='ae9165' if fmt!=1 else '402f26'
    ink='5a3823' if fmt!=1 else 'bd9656'
    s.mesh('Journal label',p+center,textile,PAPER)
    for j in range(2+(i%2)):
        x=np.linspace(-.31,.147+.186*cos(i*1.67+j)**2,4)
        ay=h*(.054-.044*j)+.001*np.sin(43.*x+i+j)
        z=.16*w*(1.-np.sqrt(np.clip(1.-(x*side/.49)**2,0.,1.)))
        s.stroke('Fading ink',center+point(wide*x,ay,z-.001),( .0018 if j==0 else .0011),ink,PAPER,3,1)

def case(s):
    s.group='30 Fieldwork'
    # Small upright posts and tenons hold the bookcase against the curve.
    for k in (-1,1):
        p=v(.812,.017,2.18+k*.456)
        s.pipe('Carved stile',[(*p,.047),(*(p+UP*.074),.043),(*(p+UP*.127),.031),
              (*(p+UP*.648),.036),(*(p+UP*.809),.047),(*(p+UP*.843),.043)],'5d402c',
              WOOD,8,1,axis=RIGHT,rough=.033,power=.69)
        for j in (.07,.401,.8):
            q=p+UP*j
            s.orb('Cap on tenon',q-.043*RIGHT,(.008,.013,.014),'755037',WOOD,8,5)
        q=p-.007*RIGHT
        for j in (.14,.719):
            s.ellipse('Binding',q+UP*j,.042,.037,.005,'967245',BRONZE,(RIGHT,BACK),11,4)
    for j in (.056,.421,.829):
        q=v(.793,j,2.18)
        s.timber('Bullnose',q,(.026,.046,.971),'745039',WOOD,bevel=.009)
        s.stroke('Bright edge',[q+.018*UP-.013*RIGHT-.469*BACK,q+.015*UP-.013*RIGHT+.469*BACK],
              .003,'ab824f',WOOD,4,1)
    for j in range(2):
        x=.915+.062*j
        q=v(x,.014,1.47-.139*j)
        # Waxed cases with worn maps tucked into the opening.
        s.lathe('Scroll tube',q,[(-.012,.071),(.011,.086),(.29,.082),(.302,.088),(.314,.088),
                   (.311,.074),(.22,.071),(.217,.004)],'74533b' if j else '584632',WOOD,12)
        s.ellipse('Rope rim',q+UP*.285,.086,.086,.008,'af844e',THREAD,(RIGHT,BACK),11,4)
        for k in range(2):
            face=rot_z(.199*(1-k)+.1*j)@rot_x(-.123+(.262*k))
            origin=q+v(.01*k,.218,.053*k-.026)
            tip=origin+face@UP*(.168+.141*k+.063*j)
            s.stroke('Map', [origin,tip],.03,'d3bc80',PAPER,9,1,axis=BACK)
            s.ellipse('Map rim',tip,.022,.021,.008,'b09159',PAPER,(face@BACK,face@RIGHT),11,4)
    # Textile bookmark threaded through the stack at the top of the case.
    for i in range(2):
        p=v(.834,.894+.054*i,2.347+.091*i)
        row=np.array([p+.068*RIGHT,p-.049*RIGHT,p-.041*UP-.062*RIGHT,p-.123*UP-.069*RIGHT+.014*BACK])
        strip=row[:,None]+np.array([-.011,.011])[None,:,None]*BACK
        s.mesh('Bookmark',strip,['a75937','668372'][i],FABRIC)
        s.stroke('Bookmark tassel',[row[-1],row[-1]-.032*UP],[.004,.012],'ad8044',THREAD,5,1)
