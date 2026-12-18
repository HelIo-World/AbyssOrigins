"""Small scale route vocabulary for the long descents.
Blender 4.5. Each row is authored in metres in the playable Y-up frame.
Master collections retain separate stones, lashings, leaves and pendants.
"""
from pathlib import Path
import sys, json, math, random
from math import pi, sin, cos, tau
import bpy
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import Form as F
F.OUT=here.parents[1]/'Assets/Resources/Reach'
F.D=here
F.OUT.mkdir(parents=True,exist_ok=True)
STONE,CLOTH,COPPER,DROP,CANE,LEAF,VINE,ICE,IVORY,JADE=range(160,170)
rng=random.Random(7283)
u=rng.uniform
report={}
def convert(x,y,z):return (1000*x,1218-1000*y,-1000*z)
def sphere(name,x,y,z,rx,ry,rz,c,mat,seg=10,n=7,power=1,**arg):
    return F.egg(name,convert(x,y,z),[1000*rx,1000*ry,1000*rz],c,mat,1,group,seg,n,power,**arg)
def rod(name,P,c,mat,n=7,k=1,closed=False):
    return F.sweep(name,[(*convert(*v[:3]),v[3]*1000) for v in P],c,mat,1,group,n,k,closed=closed)
def sheet(name,rows,c,mat,flip=False):
    return F.grid(name,[[convert(*p) for p in row] for row in rows],c,mat,1,group,flip=flip)
def ring(name,x,y,z,r,d,c,mat,axis='z',n=17):
    P=[]
    for i in range(n):
        t=tau*i/n
        P.append((x+r*sin(t),y+r*cos(t),z,d) if axis=='z' else
                 (x+r*sin(t),y,z+r*cos(t),d) if axis=='y' else
                 (x,y+r*cos(t),z+r*sin(t),d))
    return rod(name,P,c,mat,5,closed=True)
def pebble(x,y,z,sx,sy,sz,tint,seed):
    def chip(p,a,t):
        w=.94+.059*np.sin(3*a+seed)+.058*np.sin(5*a+.8*seed+1.3*t)
        p[:,:,0]=1000*x+(p[:,:,0]-1000*x)*w
        p[:,:,2]=-1000*z+(p[:,:,2]+1000*z)*w
        p[:,:,1]+=sy*141*np.sin(2*a+.3*seed)*np.cos(t)
        return p
    b=sphere('Split slate',x,y,z,sx,sy,sz,tint,STONE,10,6,.59,
             tilt=.105*sin(seed),yaw=seed,pitch=.17*sin(seed*3),fn=chip)
    v=F.world(b['p'])
    high=np.clip(.71+.40*(v[:,1]-y)/sy,.41,1.18)
    b['c']*=high[:,None]
def pad(large):
    for i in range(7 if large else 3):
        r=u(.107,.203) if large else u(.072,.178)
        s=u(.026,.081)
        a=2.4*i
        pebble(r*cos(a),.008,r*sin(a),s,s*.57,s*.8,rng.choice(('8f8769','667272','968975','718280')),a+.1)
    for i in range(4 if large else 3):
        scale=1. if large else .76
        r=(.202-.034*i)*scale
        h=(-.024+.093*i)*scale
        pebble(.02*sin(i*7),h,.023*cos(i*4),r,.103/(1+.31*i)*scale,r*.83,
            ['616264','817b64','99977d','66716e'][i],i*.47)
def flag(x,y,z,size):
    # Downstream edge split into two frayed tails. The warp direction is
    # stored independently of object height so only the free cloth flutters.
    for tag,nudge,h,c in [('Scarlet signal',0,0,'b94b36'),('Hemp selvage',-.63,.013,'edc585')]:
        rows=[]
        for i in range(11):
            s=i/10
            R=[]
            for j in range(4):
                m=(2*j/3-1) if not h else nudge+j*.039
                l=s*(.37-.068*(1-abs(m))**1.8*s**4)
                R.append((x+.008+size*(.041*sin(s*6.5)+.008*m+.037*s),
                          y+size*(.042*m*(1-.32*s)-.172*s*s+.02*sin(s*4.4)),
                          z+size*(.019+l)))
            rows.append(R)
        o=sheet(tag,rows,c,IVORY if h else CLOTH)
        o['aux'][:,0]=o['uv'][:,1]**1.65
        o['aux'][:,1]=.347
def staff():
    pad(True)
    rod('Weathered stem',[(.01,.15,0,.033),(.021,.38,.015,.031),(-.018,.68,-.01,.024),(-.029,.95,0,.021),(-.016,1.087,0,.018)],'665037',CANE,9,2)
    # Brass straps, a loop seen along the path, and a found lightstone.
    for j,(x,y,z,r) in enumerate(((.018,.399,.011,.034),(-.019,.702,-.009,.028),(-.027,.916,-.003,.024),(-.016,1.075,0,.022))):
        for k in range(3):ring('Binding',x,y+k*.011,z,r,.0067,'ccb37b' if k<2 else '67462f',COPPER if k==1 else CANE,'y',10)
    ring('Weather dial',-.024,.973,-.01,.112,.012,'6e5031',COPPER,n=22)
    ring('Beaten rim',-.024,.973,-.018,.106,.005,'e4b970',COPPER,n=23)
    for j in (-1,1):
        sphere('Bearing lug',-.024+.111*j,.969,-.011,.016,.024,.016,'d8b572',COPPER,7,5,.61)
    for col,sy,depth,kind in (('45352d',.071,-.018,CANE),('dbb26a',.061,-.043,COPPER),('a0e5cf',.044,-.066,DROP)):
        sphere('Firefly pearl',-.024,.974,depth,sy*.82,sy,sy*.47,col,kind,12,7)
    rod('Gathering hook',[(-.024,1.076,0,.012),(-.014,1.13,-.007,.010),(.016,1.157,.005,.007),(.04,1.124,0,.004)],'ab8050',COPPER,7,3)
    flag(-.02,.84,-.001,1.05)
    # Forked end with an ivory point facing along the way to deeper levels.
    rod('Marker shaft',[(-.021,.787,-.095,.012),(-.024,.789,.246,.012)],'77543c',CANE)
    for j in (-1,1):
        rod('Quill',[(-.025,.79,.246,.011),(-.025,.79+.042*j,.153,.014)],'eacb82',COPPER)
    ring('Belt ring',-.014,.555,-.019,.042,.007,'cd9e62',COPPER)
    for j in range(4):
        a=1.38*j
        x=.058*cos(a)
        z=.047*sin(a)
        rod('Loop braid',[(.015,.542,0,.004),(x,.481,z,.005),(x,.414-j*.025,z,.004)],'ab7952',CANE)
        sphere('Chime',x,.402-j*.025,z,.011,.023,.011,'ebbe72',COPPER,6,5)
def scout():
    pad(False)
    pebble(-.005,.187,.018,.088,.058,.075,'80725f',1.46)
    pebble(.001,.251,.015,.06,.036,.045,'8e6955',.2)
    ring('Wool binding',0,.188,.014,.077,.011,'ad4936',CLOTH,'y',11)['aux'][:,0]=0
    sphere('Jade',0,.291,.009,.033,.054,.036,'9fd4b5',DROP,8,6)
    flag(.004,.241,.03,.55)
def leaf(P,d,w,l,c,phase,load):
    a=np.array([cos(d),0,sin(d)])
    b=np.array([-sin(d),0,cos(d)])
    f=np.array([0,1,0])
    rows=[]
    for k,r in enumerate((0,.3,.68,1)):
        C=P+a*l*(.28*r+.36*sin(r*1.624))+f*l*(.17*sin(r*4)-r*.69)
        width=[.01,.84,1,.01][k]*w
        rows.append([C-b*width,C+f*.29*width,C+b*width])
    obj=sheet('Heartleaf',rows,c,LEAF)
    obj['c']*=np.repeat([.74,.97,1.11,.84],3)[:,None]
    obj['aux'][:,0]=load
    obj['aux'][:,1]=phase
def cascade():
    # Underside attachment at local Y=0. Sweeps grow down, then curl back.
    for j in range(9):
        x=(j-4)*.141
        z=u(-.34,.34)
        phase=u(.1,.92)
        length=[1.76,2.58,2.12,1.68,2.31,1.59,2.4,2.87,1.73][j]
        def point(t):
            return np.array([x+.105*sin(6.43*t+13*phase)+.103*t,
                -length*t,.122*sin(4.8*t+6*phase)+z+.063*t*t])
        o=rod('Rain root',[(*point(t),.032*(1-t)**2+.004) for t in np.linspace(0,1,14)],'564836' if j%2 else '697338',VINE,6)
        o['aux'][:,0]=o['uv'][:,1]**1.62
        o['aux'][:,1]=phase
        for i in range(14):
            t=.23+.74*i/14
            size=u(.109,.217)*(1.11-t*.45)
            leaf(point(t),phase*12+i*2.27,size*.33,size,rng.choice(('638038','8fa738','54894d','49935f','9cbf4b')),phase,t**1.62)
        for i in range(2):
            t=1-i*.195
            o=sphere('Condensation',*point(t),.021,.037,.022,'bef5d9' if i else 'ffe991',DROP,6,4)
            o['aux'][:,0]=t**1.62;o['aux'][:,1]=phase
def spears():
    # Fluted, chipped, milky basal ice. Each blade is asymmetric and has
    # separate dark hearts and narrow, chalky faces.
    for j in range(22):
        a=2.4*j
        r=.57*math.sqrt(j/22.)
        x,z=cos(a)*r,sin(a)*r
        y=u(.41,1.57)*(1-.69*r)
        w=u(.078,.208)
        k=u(.14,.49)
        rows=[]
        rgb=[]
        for t,b in ((-.21,.74),(.09,1.),(.57,.81),(.81,.68),(1.,.024)):
            R=[];C=[]
            for i in range(6):
                rot=tau*i/6+a
                h=t*y+.117*y*cos(rot)*t
                R.append((x+cos(rot)*w*b+h*k*cos(a),h,z+sin(rot)*w*b+h*k*sin(a)))
                col=np.array((89,145,160))*(1-t)+np.array((187,234,242))*t
                C.append(col*(.97+.14*sin(7*i+4*j)))
            rows.append([convert(*v) for v in R]);rgb.append(C)
        F.grid('Milk crystal',rows,rgb,ICE,1,group,loop=True)
        if j%3==0:
            pebble(x,.02,z,w*1.27,.162,w*1.42,'667886',a)
def petals():
    for j in range(24):
        a=2.38*j
        x=.32*cos(a)*u(.2,1.2)
        z=.28*sin(a)*u(.2,1.2)
        y=u(.087,.44)
        p=np.array([x,y,z])
        d=np.array([x*.4,.091,z*.53])
        rod('Fiddle stem',[(x*.5,-.09,z*.5,.008),(x*.72,.58*y,z*.72,.008),(*p,.006),(*(p+d),.004)],'456a41',VINE,4)['aux'][:,0]=0
        for k in range(4):
            leaf(p+d*k*.17,a+k*2.6,.035,.115,'5e993e' if k%2 else '9baa3e',0,0)
        for k in range(3):
            t=k*2.23
            pp=p+d+[.021*cos(t),.024*k,.021*sin(t)]
            sphere('Amber floret',*pp,.019,.026,.018,'eda764' if k%2 else 'ffe597',JADE,6,4)
for title,make in [('Pilgrim',staff),('Cairn',scout),('Hanging',cascade),('Rime',spears),('Amber',petals)]:
    group=title
    F.data.clear()
    make()
    for o in F.data:
        if o['kind'] not in [LEAF,VINE,CLOTH,IVORY] and o['name']!='Condensation':
            o['aux'][:,0]=0
    report[title]=F.export(title,F.data)
    # Shift copies only for a legible editable source sheet.
    for o in F.data:
        o['p'][:,0]+=1000*{'Pilgrim':0,'Cairn':.86,'Hanging':-1.63,'Rime':2.35,'Amber':-3.21}[title]
        if title=='Hanging':o['p'][:,1]-=2870
        F.source(o)
for ws in bpy.data.screens:
    for area in ws.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.overlay.show_overlays=False
            view.shading.color_type='VERTEX'
            view.region_3d.view_distance=6.85
            view.region_3d.view_location=(-.29,0.,1.32)
            view.region_3d.view_rotation=(.76532,.6309,.065,.113)
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Pilgrim.blend'),compress=True)
(here/'Pilgrim.json').write_text(json.dumps(report,indent=2),encoding='utf8')
