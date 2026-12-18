# Read real posed boundaries and highlight which original loops drive the silhouette.
from pathlib import Path
import numpy as np,bpy
def run(proof,mode,frame,pose,order,drawing):
    rows=[]
    def write(*s):rows.append(' '.join(str(x) for x in s))
    for tag,t in [('idle',0),('idle',1.42),('idle',5.2),('greet',1.65)]:
        f=frame(tag,t)
        pose(f)
        write(tag,t)
        location=drawing([list(b.head) for b in order])
        write('   XYZ mm',*(b.name+'('+','.join('%.1f'%v for v in a)+')' for b,a in zip(order,location) if b.name.split('.')[0] in ('Head','Neck','Ribs','Seat','Waist','Upper','Palm','Elbow','Forearm','Hip','Leg','Shin','Ankle','Thigh','Foot')))
        for j in (15,31):
            a,b,c=location[j:j+3]
            u=b-a;v=c-b
            write('   Knee bend',order[j].name,np.rad2deg(np.arccos(np.dot(u,v)/np.linalg.norm(u)/np.linalg.norm(v))))
        deps=bpy.context.evaluated_depsgraph_get()
        if t not in (1.42,1.65):continue
        for name in ('Sleeve • upper.001','Safari coat','Standing collar','Front rolled facing','Shoulder stripe.001'):
            o=bpy.data.objects[name];m=o.evaluated_get(deps).data
            v=np.empty((len(m.vertices),3),'f')
            m.vertices.foreach_get('co',v.ravel())
            p=drawing(v)
            width=o['knots'][1]
            write(name,'body center xz %.1f,%.1f'%(location[2][0],location[2][2]))
            for theta in (0,35):
                a=np.deg2rad(theta)
                u=(p[:,0]-location[2][0])*np.cos(a)+(p[:,2]-location[2][2])*np.sin(a)
                top=[]
                for x in np.arange(35.,170,5):
                    ids=np.where(np.abs(u-x)<=3.)[0]
                    if len(ids)==0:continue
                    i=ids[np.argmin(p[ids,1])]
                    top.append('%d=%d[%d,%d]'%(x,p[i,1],i//width,i%width))
                write('   ',theta,*top)
    (proof/(mode+'-seams.txt')).write_text('\n'.join(rows),'utf-8')
