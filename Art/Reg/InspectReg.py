"""Offscreen Blender inspection only. One multisample pass per contact sheet."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from Bench import *
def gather():
    import Skull
    Skull.make()
    if '--bare' not in sys.argv:
        for name in ('Mantle','Bell','Vest','Tin','Trailwear','Cloth'):
            if (HERE/(name+'.py')).is_file() and '--no'+name not in sys.argv:
                __import__(name).make()
def arg(key,default):
    return sys.argv[sys.argv.index(key)+1] if key in sys.argv else default
def angles(tag):
    if tag=='skull':return [(0.,0.),(37.,0.),(90.,0.),(-26.,14.),(146.,-15.),(0.,-12.)],3,426,437,218.,0.
    if tag=='canthus':return [(0.,0.),(39.,0.),(66.,0.),(82.,0.),(90.,0.),(117.,-15.)],3,152,117,252.,107.
    if tag=='eyes':return [(0.,0.),(42.,0.),(-34.,10.),(0.,0.),(-41.,-8.),(37.,0.)],3,316,248,285.,135.
    if tag=='hand':return [(0.,0.),(65.,0.),(102.,6.),(180.,0.),(-72.,-6.),(-113.,-3.)],3,205,276,866.,34.
    if tag=='belt':return [(0.,0.),(45.,0.),(-74.,0.),(165.,0.),(-38.,10.),(41.,-12.)],3,595,496,899.,0.
    if tag=='feet':return [(0.,0.),(45.,0.),(-90.,0.),(165.,0.),(-38.,15.),(41.,-12.)],3,484,457,1165.,0.
    if tag=='chest':return [(0.,0.),(45.,0.),(-78.,0.),(180.,0.),(-30.,20.),(42.,-9.)],3,685,555,608.,0.
    if tag=='turn':return [(0.,0.),(-37.,0.),(90.,0.),(-90.,0.),(143.,3.),(180.,0.)],3,795,1470,685.,0.
    if tag=='hero':return [(0.,2.),(-26.,6.),(168.,12.)],3,785,1480,682.,0.
    if tag=='back':return [(90.,0.),(-135.,-8.),(180.,0.)],3,605,511,218.,0.
    if tag=='face':return [(0.,0.),(-35.,0.),(35.,0.),(-90.,0.),(90.,0.),(153.,0.)],3,596,538,212.,0.
    if tag=='crown':return [(-40.,16.),(-12.,0.),(38.,-15.),(-158.,32.),(80.,32.),(0.,66.)],3,599,498,168.,0.
    raise ValueError(tag)
def merge(chosen,blink,smile,pose=None):
    P=[];N=[];C=[];T=[];m=0
    for o in chosen:
        p=o['p'].copy()
        if blink and 'shut' in o:p+=blink*o['shut']
        if smile and 'smile' in o:p+=smile*o['smile']
        normal=normalise(dict(o,p=p))
        v=world(p);n=normal*[1,-1,-1]
        if pose is not None:
            import Act
            mats=pose.matrix(o)
            v=(mats[:,:,:3]@v[:,:,None])[...,0]+mats[:,:,3]
            n=(mats[:,:,:3]@n[:,:,None])[...,0]
        P.append(v);N.append(n);C.append(o['c']);T.append(triangles(o['f'])+m);m+=len(p)
    return np.concatenate(P),norm(np.concatenate(N)),np.concatenate(C),np.concatenate(T)
def main(tag,output,poses=None):
    if poses is None:
        gather();configure()
        spit(PROOF/'pieces.json',report())
    use=arg('--groups','').split(',')
    chosen=[o for o in data if not use[0] or o['group'][:2] in use]
    if tag=='hand':chosen=[o for o in chosen if o['p'][:,0].mean()>0.]
    views,cols,w,h,yc,zc=angles(tag)
    rows=len(views)//cols
    scale=float(arg('--scale',1.))
    W=int(w*scale)*cols
    H=int(h*scale)*rows
    centerX=float(arg('--center-x',232 if tag=='hand' else 0.))
    center=world([centerX,float(arg('--center-y',yc)),float(arg('--center-z',zc))])
    size=float(arg('--size',w))*cols*.001
    allP=[];allN=[];allC=[];allT=[];offset=0
    m=0
    for j,(yaw,pitch) in enumerate(views):
        blink,smile=0.,0.
        if '--morph' in sys.argv:
            blink=(0.,.413,.862,1.,0.,0.)[j]
            smile=(0.,0.,0.,.26,.63,1.)[j]
        if poses is not None:
            pose=poses[j];blink=pose.blink;smile=pose.smile
        else:pose=None
        P,N,C,T=merge(chosen,blink,smile,pose)
        # Reverse portrait normals and triangles only at the Blender axis swap.
        x=(j%cols-.5*(cols-1))*size/cols
        z=(.5*(rows-1)-j//cols)*size/cols*float(H*cols)/(W*rows)
        M=rotX(radians(pitch))@rotY(radians(yaw))
        pos=(P-center)@M.T
        # Clip distant body parts before composition, so neighbours never overlap.
        visible=(abs(pos[:,0])<=size/cols*.5)&(abs(pos[:,1])<=size*(H/W)/rows*.5)
        faces=T[np.all(visible[T],axis=1)]
        idx,remap=np.unique(faces.ravel(),return_inverse=True)
        allP.append((pos[idx]+[x,z,0])[:,[0,2,1]])
        allN.append((N[idx]@M.T)[:,[0,2,1]])
        allC.append(C[idx])
        allT.append(remap.reshape(-1,3)[:,::-1]+m);m+=len(idx)
    pos=np.concatenate(allP).astype('f');normals=np.concatenate(allN)
    colors=np.concatenate(allC).astype('f')/255.
    faces=np.concatenate(allT).astype('i')
    print('Reg proof',output,W,H,len(faces),flush=True)
    mesh=bpy.data.meshes.new('Proof')
    mesh.vertices.add(len(pos));mesh.vertices.foreach_set('co',pos.ravel())
    mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    mesh.update(calc_edges=True);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    attr=mesh.color_attributes.new(name='Palette',type='BYTE_COLOR',domain='POINT')
    attr.data.foreach_set('color_srgb',np.column_stack([colors,np.ones(len(colors),'f')]).ravel())
    if '--ink' in sys.argv:mesh.normals_split_custom_set_from_vertices(normals.tolist())
    obj=bpy.data.objects.new('Proof',mesh)
    scene=bpy.context.scene;scene.collection.objects.link(obj)
    cam=bpy.data.cameras.new('Look');cam.type='ORTHO';cam.ortho_scale=size*max(1.,H/W)
    view=bpy.data.objects.new('Lens',cam)
    view.location=(0,-5,0);view.rotation_euler=(pi/2,0,0)
    scene.collection.objects.link(view);scene.camera=view
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=W;scene.render.resolution_y=H;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.display.render_aa='8'
    scene.world=bpy.data.worlds.new('Overcast')
    scene.world.color=(.445,.51,.484)
    sh=scene.display.shading
    sh.light='FLAT' if '--flat' in sys.argv else 'STUDIO'
    sh.studio_light='paint.sl'
    sh.show_specular_highlight=False
    sh.background_type='WORLD'
    sh.color_type='SINGLE' if '--gray' in sys.argv else 'VERTEX'
    sh.single_color=(.648,.614,.526)
    sh.show_object_outline=True;sh.object_outline_color=(.053,.039,.044)
    sh.show_cavity=True;sh.cavity_type='WORLD'
    sh.cavity_ridge_factor=.4;sh.cavity_valley_factor=.44
    scene.display.matcap_ssao_distance=.025
    scene.display.matcap_ssao_attenuation=1.8
    scene.display.matcap_ssao_samples=16
    sh.curvature_ridge_factor=.61;sh.curvature_valley_factor=.65
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(PROOF/(output+'.png'))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    tag=arg('--tag','face')
    main(tag,arg('--out',tag))
