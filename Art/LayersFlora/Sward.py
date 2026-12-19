"""Field-scale scythes and silver-leaf rosettes for the terraces.
Blender --background --factory-startup --python Art/LayersFlora/Sward.py -- --weave
Use --publish to export artist-edited masters, --check to compare the game meshes.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import Nursery as bed
from Geo import *

master=here/'Sward.blend'
record=here/'Sward.json'
counts=here/'Sward.counts.json'
def arc(a):
    return v(sin(a),0,cos(a)),v(cos(a),0,-sin(a))
def pigment(basal,vein,sun,t,k):
    c=mix(col(basal),col(vein),soft(.0,.56,t)[...,None])
    c=mix(c,col(sun),soft(.39,1.,t)[...,None])
    c+=k[...,None]*np.array([4.,4.,-1.])
    return c
def leaf(name,points,faces,colors,brush,normal,st,group,phase):
    count=len(points)
    aux=np.array([(.45+.55*soft(0,.68,y),phase) for x,y in st])
    addmesh(name,np.asarray(points),faces,colors,brush,group,st=st,aux=aux,
            n=norm(np.array(normal)),weight=1)
def scythes(lod,group):
    # Tall central spears, then folded outer blades, and finally two low
    # combs. The taper is drawn with a true single-vertex tip in all LODs.
    for i in range((15,10,6)[lod]):
        phase=(.6345*i+.47)%1.
        a=i*2.39996+.40*sin(i*5.1)
        along,side=arc(a)
        sideward=.034*sin(i*2.7+.31)
        t=(i*.383+.11)%1.
        origin=along*(.007+.018*t)+.013*side*sin(6.87*i)-.018*Yup
        height=.094+.096*(1.-t)+.016*sin(i*1.41+.6)
        span=.028+.093*t+.013*cos(i*2.64)
        f=.0089+.0026*cos(i*5.51)+.0022*t
        half=f*(1.,1.24,1.74)[lod]
        if i>=10:height*=.78
        roll=.58*cos(1.29*i)
        tone=sin(a*4.63+.29)
        dark=mix(col('274c3a'),col('3f642e'),t)
        green=mix(col('458846'),col('7daf4c'),t)
        end=mix(col('83b050'),col('afcd6b'),phase)
        if i in (5,12):green=col('7f984f');end=col('d4c678')
        pts=[];faces=[];inks=[];normals=[];uv=[]
        rows=((0.,.18,.37,.57,.756,.889),(0.,.46,.77),(0.,))[lod]
        for j,u in enumerate((*rows,1.)):
            curve=u*(.26+.74*u)
            sweep=.037*t*sin(pi*u)+.005*sin(u*pi*1.14)
            cen=origin+along*(curve*span)+Yup*(u*height+sweep)+side*(u*sideward+.012*sin(pi*u)*tone)
            width=half*(1.-.73*u**1.5)*(.43+.58*soft(0.,.28,u) if lod==0 else 1.)
            angle=roll+u*(.25+.34*t)+.09*sin(i+.32)
            dt=norm(along*(span*(.26+1.48*u))+Yup*(height+.037*t*pi*cos(pi*u)))
            tilt=side*cos(angle)+norm(np.cross(dt,side))*sin(angle)
            for k in ((0.,) if u==1. else (-1.,1.)):
                pts.append(cen+k*width*tilt)
                uv.append((k,u))
                normals.append(norm(Yup+along*(.33-.57*u)+side*(.36*k+.31*roll)))
                inks.append(pigment(dark,green,end,np.array(u),np.array(k))*(.92+.14*phase))
            if not j:continue
            h=2*j
            faces.append((h-2,h,h-1))
            if u!=1.:faces.append((h,h+1,h-1))
        leaf('Fountain blade %02d'%i,pts,faces,inks,137,normals,uv,group,phase)
def silver(lod,group):
    # Seven long, fluted fronds spring from the same crown. Leaf shoulders
    # lie almost horizontal, the ends turn down along the outside whorl.
    for j in range((8,6,5)[lod]):
        a=j*2.39996+.23*cos(j*.82)
        along,side=arc(a)
        phase=(j*.529+.366)%1.
        habit=(.35,.81,.52,.97,.09,.65,.92,.95)[j]
        length=.065+.107*habit
        peak=.11+.056*(1.-habit)
        lift=.158*(1.-habit)+.041
        origin=along*.013-Yup*.017
        width=(.0181+.012*habit+.0061*sin(j*1.59))*(1.,1.09,1.36)[lod]
        shift=.041*cos(j*5.64+.82)
        rot=.59*sin(j*3.73)-.19
        cup=.4+.51*phase
        def pose(u,k):
            # A short petiole opens into a slightly asymmetrical spatulate
            # blade. Near geometry carries a V-shaped rib and upturned edge.
            x=length*(.224*u+.776*u**1.69)
            y=lift*u+peak*.77*sin(pi*u*.96)
            r=sin(pi*max(.002,min(.999,(u-.074)*.969)))
            size=width*(.087+.94*r**.61)*(.79+.44*u)
            if lod>0 and not u:size=width*.26
            skew=(.3+.7*u)*rot+.21*sin(4.3*u+j)
            wave=.072*sin(27.5*u+2.21*j+2.4*k)
            p=origin+along*x+Yup*y+side*(u*u*shift-.31*shift*sin(pi*u))
            p+=size*k*(side*cos(skew)+Yup*sin(skew))*(1.+.053*k+wave)
            p+=size*abs(k)*(Yup*(.18*cup+.18*u+wave)-along*(.22+.16*habit))
            p+=.008*(.36-abs(k))*sin(pi*u)*along
            return p
        points=[];uv=[];normals=[];colors=[];faces=[]
        rows=((0.,.144,.263,.395,.522,.648,.769,.867,.944),(0.,.299,.52,.766),(0.,.57))[lod]
        strip=(-1.,0.,1.) if lod==0 else (-1.,1.)
        m=len(strip)
        for row,u in enumerate((*rows,1.)):
            for k in ((0.,) if u==1. else strip):
                p=pose(u,k)
                f=pose(u+.012,k)-pose(max(0,u-.012),k)
                b=pose(u,k+.05)-pose(u,k-.05)
                n=norm(np.cross(f,b))
                n*=1. if n[1]>0 else -1.
                n=norm(n*.59+.48*Yup+along*.13-k*side*.095)
                c=pigment('285038',mix(col('387d49'),col('729a42'),phase),
                          mix(col('7eb45e'),col('b9c775'),habit),np.array(u),np.array(k))
                c*=.95+.11*phase+.047*cos(a)
                c+=max(0.,1.-abs(k))*np.array([11.,9.,.0])*sin(u*pi)
                points.append(p);colors.append(c);normals.append(n);uv.append((k,u))
            if row:
                for i in range(m-1):
                    start=(row-1)*m+i
                    if u==1.:faces.append((start,row*m,start+1))
                    else:faces.extend(((start,start+m,start+1),(start+m,start+m+1,start+1)))
        leaf('Silver rosette %02d'%j,points,faces,colors,138,normals,uv,group,phase)
def petiole(name,a,b,side,r,g):
    # The stem and the three leaflets all meet the same central point.
    n=norm(Yup-.31*side)
    w=side*r
    leaf(name,[a-w,a+w,b-w*.52,b+w*.52],[(0,2,1),(1,2,3)],
         [col('345a36'),col('375929'),col('9fad55'),col('b4c653')],140,
         [n]*4,[(-1,0),(1,0),(-1,1),(1,1)],g,.45)
def sorrel(lod,g):
    # A three-lobed carpet plant. Fine pleats, a pale chevron and a
    # notched heart-shaped tip survive as one painted mark at distance.
    for i in range((5,4,3)[lod]):
        along,side=arc(i*2.399-.61)
        size=(.062,.049,.038,.047,.039)[i]
        base=(.019 if not i else .074+i*.013)*along-.018*Yup
        top=base+along*.018+Yup*(.117-i*.014+.012*sin(i*4.7))
        if lod<2:petiole('Clover stalk',base,top,side,.0028,g)
        for j in range(3):
            a,b=arc(2.0944*j+.83*i+.37)
            phase=(.667*j+i*.154)%1.
            q=norm(a+(.07+.27*sin(i+2*j))*Yup)
            tilt=.22*sin(5*i+1.55*j)
            r=norm(b+Yup*tilt)
            n=norm(np.cross(q,r)+.35*Yup)
            uv=[(0,0),(-.27,.21),(-.54,.61),(-.47,.9),(-.24,1.),(0,.88),
                (.23,.987),(.49,.91),(.55,.62),(.24,.21),(0,.54)]
            if lod==1:uv=[(0,0),(-.52,.64),(-.27,1.),(.27,.98),(.51,.64)]
            if lod==2:uv=[(0,0),(-.49,.89),(.49,.87)]
            pts=[];ns=[];c=[]
            for k,t in uv:
                h=.129*sin(t*pi)+.21*abs(k)-.14*t*t
                pts.append(top+size*(t*q+k*r+h*Yup))
                ns.append(norm(n-.37*k*r+.11*(t-.4)*q))
                c.append(mix(col('356638'),mix(col('92bb51'),col('67b372'),phase),min(1.,1.18*t)))
            faces=[(10,k,(k+1)%10) for k in range(10)] if lod==0 else [(0,k,k+1) for k in range(1,len(uv)-1)]
            leaf('Notched leaflet',pts,faces,c,139,ns,uv,g,phase)
def awn(lod,g):
    # Twin nodding ears. Make the drift visible at calf height while the
    # seed husks stay attached to their stalks under a gust.
    for i in range(2):
        axis,side=arc(i*2.61+.61)
        phase=.2+.63*i
        def bent(t):
            return (.016+.057*t*t)*axis+(.372-.085*i)*t*Yup+side*.031*sin(t*2.37)-Yup*.018
        count=(5,3,1)[lod]
        for j in range(count):
            petiole('Slender stem',bent(j/count),bent((j+1)/count),side,.0026,g)
        if lod==2:
            n=norm(Yup+.53*axis)
            b=bent(.76);c=bent(1.04);m=bent(.9)
            leaf('Bent ear',[b,m-.018*side,m+.018*side,c],[(0,1,2),(1,3,2)],
                 [col('b68d43'),col('ecbe62'),col('f3d680'),col('fff0b5')],141,
                 [n]*4,[(0,0),(-1,.46),(1,.46),(0,1)],g,phase)
            continue
        for k in range((8,5)[lod]):
            v=k/(7 if not lod else 4)
            a,r=arc(2.39*k+i*.4)
            origin=bent(.736+.221*v)
            w=.0076 if not lod else .0126
            d=(.013-.006*v)*a+.035*Yup
            mid=origin+d*.56
            n=norm(Yup*.87+a*.68)
            pts=[origin,mid-w*r,mid+.004*a,mid+w*r,origin+d,origin+1.43*d+.002*a]
            faces=[(0,1,2),(2,3,0),(1,4,2),(2,4,3),(2,5,4)]
            idx=[0,1,2,3,4,5] if not lod else [0,1,3,4]
            uv=[(0,0),(-1,.54),(0,.54),(1,.54),(0,.96),(0,1)]
            keys=['9b804a','eeb363','eddc83','eec165','f5e4a9','f6df9e']
            if lod:faces=[(0,1,2),(1,3,2)]
            leaf('Amber grain',[pts[j] for j in idx],faces,[col(keys[j]) for j in idx],141,
                 [n]*len(idx),[uv[j] for j in idx],g,phase)
specimens=(('Windgrass',scythes),('Groundleaf',silver),('Sorrel',sorrel),('GoldenAwn',awn))
def author():
    if master.exists() and (not record.exists() or bed.sha(master)!=json.loads(record.read_text())['master']):
        raise RuntimeError("Sward.blend has artist edits. Export with --publish instead.")
    for slot,(name,make) in enumerate(specimens):
        for lod in range(3):
            data.clear()
            key=name+str(lod)
            make(lod,key)
            for i,obj in enumerate(data):
                mesh=bed.Form.source(obj)
                mesh['order']=i
                mesh['specimen']=key
                offset=(.54*(lod-1),.53*(slot-1.5),0.)
                mesh['rest']=offset
                mesh.location=offset
    for code,mat in bed.Form.mats.items():
        mat.name={137:'Fountain grass',138:'Pale midrib',139:'Wood sorrel',140:'Stalk',141:'Wild oat'}[code]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.shading.color_type='VERTEX'
                view.shading.show_cavity=True
                view.overlay.show_overlays=False
                view.region_3d.view_distance=1.94
                view.region_3d.view_location=(0.,0.,.058)
                view.region_3d.view_rotation=(.92388,.38268,0.,0.)
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
    record.write_text(json.dumps({'master':bed.sha(master),'brush':bed.sha(Path(__file__))},indent=1))
def export_all(check):
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False)
    env=bed.ENV
    bed.Form.OUT=here.parents[1]/'Proof'/'Scarp'/'Readback' if check else env
    bed.Form.OUT.mkdir(exist_ok=True,parents=True)
    stats={}
    for name,_ in specimens:
        for lod in range(3):
            key=name+str(lod)
            data.clear()
            subset=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and ob['specimen']==key]
            for ob in sorted(subset,key=lambda o:(o['order'],o.name)):bed.read_obj(ob)
            stats[key]=bed.Form.export(key,data)
            if check:assert bed.sha(bed.Form.OUT/(key+'.meshbin'))==bed.sha(env/(key+'.meshbin')),key
    if not check:counts.write_text(json.dumps(stats,indent=1))
    else:print('SWARD all 12 game meshes match Blender master.')
if '--weave' in sys.argv:author()
if set(sys.argv)&{'--weave','--publish','--check'}:export_all('--check' in sys.argv)
