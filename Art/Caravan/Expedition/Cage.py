"""Riko portrait study. Half cage in millimetres, looking towards the viewer.
Coordinates are lateral, down from eye level, forward. The two halves are
joined by Blender's editable mirror, ahead of subdivision.
"""
import bpy, bmesh, numpy as np
import math
from math import sin,cos,pi
from mathutils import Vector
C=874.
def world(p):
    x,y,z=p
    return (x*.001,-z*.001,(C-y)*.001)
def asarray(ob,k=None):
    data=ob.data.vertices if k is None else k.data
    a=np.empty((len(data),3),'f')
    data.foreach_get("co",a.ravel())
    return a[:,[0,2,1]]*[1000,-1000,-1000]+[0,C,0]
def update(ob,fn):
    m=ob.data
    for k in ([None]+list(m.shape_keys.key_blocks) if m.shape_keys else [None]):
        pts=fn(asarray(ob,k))
        (m.vertices if k is None else k.data).foreach_set('co',np.ascontiguousarray(((pts-[0,C,0])*[.001,-.001,-.001])[:,[0,2,1]],'f').ravel())
    m.update()
def obj(n,p,f,mat,sub=0,mirror=False,group='01 • Sculpt',flip=False):
    col=bpy.data.collections.get(group)
    if not col:
        col=bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(col)
    me=bpy.data.meshes.new(n)
    me.from_pydata([world(t) for t in p],[],[tuple(fc) if flip else tuple(reversed(fc)) for fc in f])
    me.update()
    me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool))
    ob=bpy.data.objects.new(n,me)
    col.objects.link(ob)
    me.materials.append(mat)
    if mirror:
        m=ob.modifiers.new('Centre seam','MIRROR')
        m.use_clip=True;m.merge_threshold=.000015
    if sub:
        m=ob.modifiers.new('Soft planes','SUBSURF')
        m.levels=min(2,sub);m.render_levels=sub;m.show_only_control_edges=True
    return ob
def surface(name,rows,material,subd=0,loop=False,**kw):
    cols=len(rows[0]);fs=[]
    for j in range(len(rows)-1):
        for i in range(cols if loop else cols-1):
            a=j*cols+i;b=j*cols+(i+1)%cols
            fs.append((a,b,b+cols,a+cols))
    return obj(name,[p for row in rows for p in row],fs,material,subd,**kw)
def hairline(name,points,mat,side=1,scale=1,group='02 • Expression'):
    col=bpy.data.collections.get(group)
    if not col:col=bpy.data.collections.new(group);bpy.context.scene.collection.children.link(col)
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.resolution_u=5;data.bevel_depth=.001*scale;data.bevel_resolution=3;data.use_fill_caps=True
    s=data.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
    for pt,(x,y,z,w) in zip(s.bezier_points,points):
        pt.co=world((x*side,y,z))
        pt.radius=w;pt.handle_left_type='AUTO';pt.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,data)
    data.materials.append(mat);col.objects.link(ob);return ob
# Upper lid arc, canthi and waterline. Start just above the nasal corner.
eye2=np.array([
 (27,-13),(31,-17.5),(37,-20.4),(44,-21.75),(51.8,-21.2),(59,-18.4),(64.3,-13.9),
 (67.7,-8.3),(69.5,-2.3),(69.8,4.5),(69.0,9.5),(66.7,13.5),(62.8,15.6),
 (57.9,16.8),(52.5,17.5),(46.5,17.65),(40.4,17.42),(34.8,16.98),(30,16.15),
 (26.3,14.6),(24.,11.7),(23.,7.),(22.7,.15),(24.0,-7.)])
eye2[:,0]=45.67+(eye2[:,0]-46.2)*.933
eye2[:,1]=eye2[:,1]*.92+1.01
def orbit(x,y):
    return 101.6-.00443*x*x-.0012*y*y-.0063*(x-46)**2+1.5*(y/20)
def cornea(x,y):
    a=(x-46.45)/23.9;b=(y+1.7)/20.65
    return orbit(x,y)-.88+3.62*(1-a*a-b*b)-4.0*np.maximum(0,a*a+b*b-1.015)
# In this side of the face the first four tracks carry the nose, the
# following six support the eye. Cheekbone and jaw have independent turns.
def head(M):
    vertices=[];faces=[];rows=[]
    def row(a,b): 
        assert len(a)==10 and len(b)==10
        rows.append(a+b)
    def mid(y,depths,rest,xs=(0,4.5,10,17,26,36,47,58,68,76)):
        row([(x,y,z) for x,z in zip(xs,depths)],[(x,y+dy,z) for x,z,dy in rest] if y<-30 else rest)
    mid(-112,[36,36,35,34,32,28,23,17,10,4],[(48,-3,0),(49,-15,0),(48,-26,0),(44,-39,0),(38,-53,0),(31,-63,0),(24,-69,0),(16,-73,0),(8,-75,0),(0,-76,0)],(0,3,7,11,16,23,30,37,42,46))
    mid(-88,[77,77,76.8,76,75,72,68,62,55,44],[(72,32,0),(76,16,0),(77,-3,0),(75,-23,0),(70,-46,0),(64,-66,0),(54,-82,0),(38,-96,0),(19,-102,0),(0,-103,0)],(0,4,8,14,22,31,41,51,59,67))
    mid(-60,[97,97,96,95,93,90,86,81,75,66],[(80,53,0),(86,38,0),(89,16,0),(90,-9,0),(88,-36,0),(81,-66,0),(69,-90,0),(51,-108,0),(26,-119,0),(0,-121,0)])
    mid(-41,[103.2,103,102.6,102,100.6,98.4,94.5,89.9,84.7,75.4],[(82,63,0),(87,47,1),(91,26,1),(93,-4,1),(92,-37,1),(87,-66,1),(76,-92,1),(57,-111,1),(29,-124,1),(0,-127,1)])
    def skull(d,z,back,off=0):
        return [(x+(d if x else 0),off+j,q+z+(back-z)*[0,0,.05,.18,.35,.61,.80,.92,.97,1][i]) for i,(x,q,j) in enumerate(
        [(82,67,0),(87,52,0),(90,34,0),(91,6,-1),(91,-26,-2),(85,-61,-3),(73,-90,-4),(54,-110,-4),(29,-121,-4),(0,-124,-4)])]
    row([(0,-26,104),(4.5,-26,103.7),(10,-25,103.2),(17,-24,102.3),(26,-29,100.8),(36,-32,98),(47,-33,95),(58,-32,90),(68,-29,84.6),(76,-23,76.5)],skull(.6,-1,-1,-23))
    mid(-15,[104,103.8,103,101.8,0,0,0,0,0,76],skull(.2,0,-1,-14))
    mid(-6,[103.9,103.5,102.8,101.2,0,0,0,0,0,75.6],skull(-.1,.2,0,-5))
    mid(4,[104.3,103.8,102.8,101.35,0,0,0,0,0,76.1],skull(-.1,.7,1,4))
    mid(13,[105.8,105,103.5,101.5,0,0,0,0,0,76.9],skull(-.1,1.1,2,12))
    mid(20,[108.2,107,104.3,102,0,0,0,0,0,77.2],skull(-.3,1.1,4,19))
    row([(0,25,112.8),(4.5,25,110),(10,26,105.1),(17,24.5,102.5),(26,25,100.3),(36,25,97.6),(47,25.6,94.8),(58,25.8,90),(68,25.8,85),(76,25.5,77.1)],skull(-.65,.3,5,25.5))
    row([(0,29,114.3),(4.2,29.4,111.5),(10,30,105.4),(17,30,102.9),(26,30,101.1),(36,31,98.5),(47,32,94.4),(58,32,89.2),(68,32,83.2),(76,32,75.4)],skull(-1.3,-1,7,31.5))
    row([(0,32,113),(4.3,32,110.6),(10,33.5,105.6),(17,35,103.7),(26,36,101.5),(36,37,98.8),(47,38.5,94.1),(58,39,88.2),(68,39,81.6),(75.7,39,73.4)],skull(-2.55,-3.5,10,36.8))
    row([(0,36,108.6),(4.4,36.2,107.4),(10,37.5,105.45),(17,40,103.8),(26,42,101.5),(36,44,98.1),(47,46,93.1),(58,46,86.7),(68,46,78),(75,45,68)],skull(-4.1,-8.7,16,42))
    row([(0,43,106),(4.7,43,105.9),(11,44,105.1),(17.7,46,103.8),(25.8,48,101.4),(36,50,97.8),(46.5,52,92.6),(57.7,53,85.2),(67,52.8,75.2),(73.7,51,63)],skull(-6.4,-16.1,23,46))
    # Mouth loops run into the nasolabial plane; no separate projecting lip.
    row([(0,50,105.8),(6,50,105.3),(12,49.8,104.3),(18,50,103.2),(24,51,101.9),(34,55,98.3),(45,57,91.7),(56,58.4,83.6),(65.6,58,72.5),(72,56.5,58)],skull(-9,-22,30,50))
    row([(0,56,105.95),(6,56,105.6),(12,55.5,104.5),(17,54.4,103.3),(21.5,53.5,102.2),(33,58.8,98),(44,61,91.5),(55,62,82.4),(64,61.6,70.6),(70,59.9,56)],skull(-12,-27,36,53))
    row([(0,59.8,105.4),(6,59.6,105.18),(12,58.7,104.3),(17,57,103.2),(21,54.8,102),(32,62.4,97.8),(43,65.3,90.8),(53,66,81.3),(62,65,69),(67.6,63,54)],skull(-15,-31,42,55))
    row([(0,62,105.5),(6,61.6,105.2),(12,60.5,104.2),(17.4,58.5,103.1),(22,56,101.7),(31.5,66.8,97.3),(42,69.5,89.2),(52,69.8,79),(59,68.4,66),(65,66,51)],skull(-19,-33,48,57.4))
    row([(0,66.5,104.2),(6,66.3,103.9),(12,65.4,103.5),(18,63.6,102.6),(24,62.8,100.8),(31.4,71.5,96.1),(40,73.4,87.8),(49,73.6,77),(56,72,63.8),(60,69.3,48)],skull(-24,-35,53,60))
    row([(0,74,102.1),(5.6,74.1,101.9),(11.5,74.6,101.4),(17.4,75,100.2),(23.5,75.7,98.3),(30,77.5,93.4),(38,78.2,85.6),(46,77.6,74),(51,76,59),(54,73,44)],[(55,69,28),(55,67,14),(54,65,0),(52,64,-14),(48,63,-28),(43,62,-41),(36,61,-52),(27,60,-59),(15,60,-63),(0,60,-65)])
    row([(0,84,96.5),(5,84,96.2),(10.5,84,95.8),(16,84,94.6),(21,84,92.2),(27,84,88),(33,83.6,80.2),(38,82,70),(42,80,56),(44,77,41)],[(45,73,27),(45,71,14),(44,70,1),(42,68,-12),(39,67,-24),(35,66,-34),(29,65,-43),(22,64,-50),(12,64,-54),(0,64,-56)])
    row([(0,91,85.3),(4.5,91,85.2),(9,90.8,84.4),(13,90.4,83),(17.3,90,81),(21.5,89.4,77.5),(26,88,73),(30,86.1,64),(33,83.7,52),(34,80,39)],[(35,77,26),(35,74,13),(34,72,1),(33,70,-9),(31,69,-18),(27,68.3,-25),(23,68,-32),(17,67,-37),(10,67,-40),(0,67,-41)])
    row([(0,94,71),(3.9,94,71),(7.5,93.6,70),(10.9,93,68),(14,92,65),(16.9,91,61),(20,89,56),(22.3,86.7,50),(24,84.4,43),(25,81.6,35)],[(25,78.5,25),(25,76,13),(25,74,1),(24,73,-6),(22,72,-12),(19,71,-18),(16,70,-24),(12,69,-28),(7,69,-31),(0,69,-32)])
    row([(0,90,50),(2.6,90,50),(5,89.8,49),(7,89.4,48),(9,89,47),(11,88,45),(13,87,42),(15,85.5,38),(16,84,34),(17,82,29)],[(17,80,23),(17,78,13),(17,77,3),(16,76,-3),(15,75,-8),(13,74,-12),(10,73,-16),(7,73,-18),(4,72,-19),(0,72,-20)])
    # The jaw turns in under the ear, instead of following the skull to the nape.
    side=[
    [(81,24,67),(85.7,23,53),(87.6,22.4,32),(87.3,20.9,8),(86.5,19,-21),(81,16,-52),(70,14,-84),(51,13,-104),(28,13,-116),(0,13,-119)],
    [(80.8,31,65),(85,29,51),(87.1,28,31),(87,26,7),(86,24,-21),(80,22,-52),(69.6,20,-83),(51,19,-102),(28,19,-115),(0,19,-118)],
    [(80.5,36,63),(84.5,34,49),(86.7,33,28),(86.4,30,6),(85,29,-22),(79,27,-52),(68,26,-82),(51,25,-100),(28,25,-112),(0,25,-115)],
    [(80.3,42,62),(83.9,40,48),(86,37,27),(85.3,35,6),(83,33,-20),(77,31,-50),(66,30,-81),(50,30,-98),(27,30,-110),(0,30,-113)],
    [(79.6,47,60),(83.1,45,45),(84,42,27),(82,39,6),(80,38,-18),(74,36,-49),(64,35,-79),(49,34,-97),(27,34,-107),(0,34,-110)],
    [(78.9,51,58),(81.1,49,43),(81,46,24),(79.7,43,5),(77,42,-17),(71.7,40,-46),(62,39,-76),(48,38,-94),(27,38,-103),(0,38,-106)],
    [(77.2,55,56),(78.6,53,41),(78,50,22),(76,47,4),(74,46,-16),(68,44,-45),(59,43,-73),(46,42,-90),(25,42,-100),(0,42,-102)],
    [(74,58.6,53),(75,56.5,39),(74,54,21),(72,51,4),(70,50,-15),(64,48,-43),(56,47,-70),(43,46,-86),(24,46,-96),(0,46,-98)],
    [(70,62,49.5),(70.6,59.5,36.3),(69,57,19),(67,55,4),(65,54,-14),(60,52,-42),(52,51,-66),(41,50,-82),(23,50,-92),(0,50,-94)],
    [(63.9,66,46),(64,63.3,32),(63,61,17),(61,59,3),(59.6,58,-14),(55,56,-39),(48,55,-61),(37,54.5,-76),(21,54,-85),(0,54,-87)]]
    for j,curve in enumerate(side): 
        q=rows[10+j]
        q[10:]=curve
        x,y,z=q[9]
        q[9]=(.90*x+.10*q[8][0],y,(curve[0][2]+q[8][2])*.5)
    for j in range(20,24):
        for i in range(10,20):
            x,y,z=rows[j][i]
            rows[j][i]=(x,y+3.5*(1-(j-20)*.25),z-14*max(0,(i-13)/6)*(1-(j-20)*.25))
    # Complete the frontal and posterior vault under the helmet.
    rows[0]=[(x*1.25,-111,(z+20)*1.31-18) for x,y,z in rows[0]]
    rows[1]=[(x*1.044,-86,(z+15)*1.05-15) for x,y,z in rows[1]]
    # Ease the back of the head from the temple to the nape.
    # Keep every row ordered even where it tucks sharply above the neck.
    for j in range(8,23):
        for i in range(10,20):
            x,y,z=rows[j][i]
            t=min(1.,max(0.,(i-10)/5))
            t=t*t*(3-2*t)
            dest=[6.5,12,17.1,21.7,25.8,29.9,34,38,42,46,50,54,60,65,68][j-8]
            rows[j][i]=(x,y*(1-t)+dest*t,z)
    # Local relax on the side panels only, leaving the eyes and silhouette intact.
    for _ in range(4):
        keep=[r[:] for r in rows]
        for j in range(4,21):
            for i in range(10,20):
                a,b,c=[np.array(keep[r][i]) for r in (j-1,j,j+1)]
                rows[j][i]=tuple(.68*b+.16*a+.16*c)
    def vtx(v):
        x,y,z=v
        temple=max(0,min(1,(x-46)/34))*max(0,min(1,(-y-6)/27))*max(0,min(1,(z-10)/33))
        jaw=max(0,min(1,(y-60)/26))*max(0,min(1,(z-8)/54))
        # Bring the under-chin plane towards the throat; shorten the nasolabial step.
        y+=jaw*(1.3+3.6*math.exp(-((z-43)/21)**2))
        under=max(0,min(1,(y-36)/27))*max(0,min(1,(x-30)/32))
        y-=under*(2.82*math.exp(-((z+6)/32)**2)+1.65*math.exp(-((z-13)/30)**2))
        x-=under*2.3*math.exp(-((z+2)/26)**2)
        x-=1.34*math.exp(-((y-72)/13)**2)*max(0,min(1,(x-30)/30))
        z+=1.65*math.exp(-((y-55)/16)**2-(x/28)**2)
        z+=1.13*math.exp(-((y-29)/4)**2-(x/7)**2)
        z-=2.4*jaw*math.exp(-((z-83)/17)**2)
        # Pull the rear margin into the nape, preserve the mass behind the ear.
        y-=max(0,min(1,(y-28)/38))*max(0,min(1,(-z+12)/55))*10.6
        x-=2.23*max(0,min(1,(x-55)/30))*math.exp(-((y-7)/20)**2)
        vertices.append((x-6.9*temple,y,z-6.8*temple));return len(vertices)-1
    ids={}
    for j,r in enumerate(rows):
        for i,v in enumerate(r):
            if 3<i<9 and 4<j<10:continue
            ids[i,j]=vtx(v)
    for j in range(1,len(rows)):
        for i in range(1,20):
            if i in range(4,10) and j in range(5,11):continue
            faces.append((ids[i-1,j-1],ids[i,j-1],ids[i,j],ids[i-1,j]))
    border=([ids[i,4] for i in range(3,9)]+[ids[9,j] for j in range(4,10)]+[ids[i,10] for i in range(9,3,-1)]+[ids[3,j] for j in range(10,4,-1)])
    rim=np.array([(x,y,orbit(x,y)) for x,y in eye2]);outer=np.array([vertices[i] for i in border])
    for t,relief in ((.36,.38),(.80,.42),(1.,0),(1.024,-1.65),(.98,-5.21)):
        p=outer+(rim-outer)*t
        p[:,2]+=relief
        loop=[vtx(c) for c in p]
        for i in range(len(loop)):
            k=(i+1)%len(loop)
            faces.append((border[i],border[k],loop[k],loop[i]))
        border=loop
    # Close the scalp and throat behind hair. Conform the bottom bands of the
    # cheeks independently so the underside runs back to a lifted jaw angle.
    for j,stem in ((0,[(-129,.71,-18),(-137,.37,-18),(-140,.113,-18)]),(len(rows)-1,[(77,.77,4),(73,.33,0)])):
        border=[ids[i,j] for i in range(20)]
        last=np.array([vertices[k] for k in border])
        for h,s,base in stem:
            loop=[vtx((x*s,h,(z-base)*s+base)) for x,_,z in last]
            for i in range(19):
                f=[border[i],border[i+1],loop[i+1],loop[i]]
                faces.append(f if j else f[::-1])
            border=loop
        faces.append(border if j else border[::-1])
    result=obj('01   Riko  /  face cage',vertices,faces,M['skin'],3,True)
    return result
