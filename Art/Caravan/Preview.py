"""Draw the base-colour portion of the custom facial shader in Blender.
Used by Workbench and material preview. This is NOT a render or photo projection:
the eyes, glass and inset tags are parameterized in the same local UV axes as
the Unity material. Camera highlights shown in this proof are for a front view.
No add-on, driver or executable text block is needed to open the file.
"""
import numpy as np
import bpy
from Form import soft, mix, col

def colour(v):
    return np.asarray(v,float)
def rgb(a,b,t):return mix(a,b,np.asarray(t)[...,None])
def dot(x,y,u,v,a,b,width=.027):
    return 1.-soft(1.-width,1.+width,np.hypot((x-u)/a,(y-v)/b))
def linear2srgb(a):
    a=np.maximum(a,0)
    return np.where(a<.0031308,12.92*a,1.055*np.power(a,1/2.4)-.055)
def grid(size=512):
    axis=(np.arange(size)+.5)/size-.5
    return np.meshgrid(axis,-axis)
def eye(g):
    ix,iy=grid()
    x=ix*62./(13.27 if g else 13.08)
    y=(iy*60.+(.91 if g else 1.64))/(16.49 if g else 15.6)
    x*=.9+.1*soft(-.91,.03,y)
    d=np.hypot(x,y)
    root=colour([.116,.047,.026] if g else [.016,.051,.039])
    mid=[.684,.369,.053] if g else [.055,.247,.123]
    rim=[.054,.024,.033] if g else [.017,.032,.042]
    honey=[1.114,.879,.387] if g else [.416,.714,.327]
    iris=rgb(root,mid,soft(-.74,.31,y))
    iris=rgb(iris,honey,soft(.07,.88,y+.23*abs(x)))
    caustic=soft(.18,.83,y+.38*abs(x))*soft(.46,.67,d)*soft(.91,.72,d)
    iris+=(.179 if g else .116)*caustic[...,None]*([1,.872,.465] if g else [.893,.95,.565])
    iris=rgb(iris,root,.34*soft(.705,.53,np.hypot(x*1.126+.015,y*.902+.128)))
    sparkle=soft(.715,.828,d)*soft(.892,.82,d)*soft(.06,.73,y+.31*abs(x))
    iris=rgb(iris,[1.04,.856,.446] if g else [.531,.797,.497],sparkle*.71)
    v=y+(.168 if g else .142)
    u=x*(1.+.234*soft(-.087,.70,v) if g else 1.+.063*v)
    pupil=dot(u,v,0,0,.239 if g else .436,.63 if g else .472,.014)
    inside=colour([.028,.009,.013] if g else [.004,.014,.015])+soft(-.15,.41,y)[...,None]*([.042,.021,.011] if g else [.011,.041,.026])
    iris=rgb(iris,inside,pupil)
    r=.864 if g else .873
    iris=rgb(iris,rim,soft(r-.009,r+.009,d))
    sclera=rgb([.601,.558,.592],[.972,.954,.939],soft(-.71,-.18,(iy*60.-1.4+.0065*(ix*62.)**2)/19.))
    fleck=np.arctan2(y+.117,x+.0001)
    broken=soft(.08,.99,np.sin(16.*fleck+.52))*.47+.53
    edging=soft(.59,.798,d)*soft(.842,.79,d)
    iris+=(edging*broken*soft(-.1,.61,y))[...,None]*([.098,.107,.102] if g else [.105,.139,.091])
    cells=rgb(iris,sclera,soft(.991,1.009,d))
    cells+=soft(-.2,-.8,y)[...,None]*soft(.884,.867,d)[...,None]*[.036,.031,.068]
    dot1=dot(x,y,.774,-.337,.195,.159) if g else dot(x,y,-.565,-.424,.213,.187)
    dot2=dot(x,y,-.157,.222,.075,.055,.07) if g else dot(x,y,.185,.148,.079,.069,.07)
    glint=dot(x,y,-.414 if g else .489,.522 if g else .537,.047,.035,.16)
    cells=rgb(cells,[1.165,1.135,1.126],np.maximum(.99*dot1,.64*glint))
    return linear2srgb(rgb(cells,[1.,.984,.85],dot2*(.73 if g else .562)))
def instrument(g):
    x,y=grid(384)
    x*=2;y*=2
    d=np.hypot(x,y)
    if g:
        bright=rgb([.067,.023,.098],[.469,.163,.458],soft(-.53,.674,y))
        glint=rgb([.501,.629,1.011],[1.,.633,.596],soft(-.6,.56,x))
        inside=rgb([.026,.016,.048],[.143,.062,.121],soft(.14,.92,y))
        orb=rgb(inside,bright,soft(.705,.751,np.hypot(x-.102,y-.231)))
        orb+=glint*((.14+.93*soft(.02,.952,y))*soft(.54,.979,d))[...,None]
        orb+=soft(.709,1.,-y)[...,None]*[.11,.104,.167]
        u=x+.311;v=y+.476
        orb=rgb(orb,[1.34,1.295,1.343],.91*dot(.864*u+.502*v,-.502*u+.864*v,0,0,.274,.212))
        orb+=dot(x,y,-.204,-.135,.097,.084)[...,None]*[1.08,.976,1.074]
    else:
        orb=rgb([.016,.019,.027],[.053,.135,.153],soft(.13,.91,y))
        orb+=(soft(.56,.88,d)*(.84+.46*y))[...,None]*[.119,.246,.287]
        orb=rgb(orb,[1.,1.1,1.15],.91*dot(x,y,-.391,-.39,.226,.15))
        orb+=dot(x,y,.31,.433,.051,.051,.05)[...,None]*.561
    return linear2srgb(orb)
def head(g):
    skin=col('dfbd89' if g else 'f6dabe')/255
    x,y=grid(384 if g else 8)
    if not g:return np.broadcast_to(skin,(*x.shape,3))
    edge=np.maximum(abs(x*80)-9.05,abs(y*80)-15.48)
    mark=linear2srgb(rgb([.135,.047,.042],[.409,.135,.102],soft(-.87,-1.12,edge)))
    return rgb(skin,mark,soft(.135,-.135,edge))
def paint_image(name,arr):
    h,w,_=arr.shape
    img=bpy.data.images.new(name,width=w,height=h,alpha=False,float_buffer=False)
    img.colorspace_settings.name='sRGB'
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:3]=np.clip(arr,0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.pack()
    img.use_fake_user=True
    return img

def arrange(src):
    # Vertex swatches become a tiny padded UV quilt in solid/texture mode.
    # Palette remains editable for the actual export.
    jobs=[];layout={}
    for i,o in enumerate(src):
        if o['kind'] in (40,41,42,43,47,49,50):continue
        h,w,loop,closed=o['layout']
        jobs.append((i,h,w,loop,closed))
    width=1024
    x=y=H=0
    for i,h,w,loop,closed in sorted(jobs,key=lambda t:-t[1]):
        if x+w+7>width:x=0;y+=H+7;H=0
        layout[i]=(x,y)
        H=max(H,h)
        x+=w+7
    height=y+H+7
    quilt=np.zeros((height,width,3),'f')
    keys={}
    for i,h,w,loop,closed in jobs:
        o=src[i]
        x,y=layout[i]
        f=o['f'][:,::-1]
        u=f%w;v=f//w
        c=np.clip(o['c']/255.,0.,1.)
        c=c*(.895+.105*o['aux'][:,:1])
        c=c.reshape(h,w,3)
        if loop:
            u=np.where((np.ptp(u,axis=1)[:,None]>1)&(u==0),w,u)
            c=np.concatenate([c,c[:,:1]],axis=1)
        if closed:
            v=np.where((np.ptp(v,axis=1)[:,None]>1)&(v==0),h,v)
            c=np.concatenate([c,c[:1]],axis=0)
        c=np.pad(c,((3,3),(3,3),(0,0)),mode='edge')
        quilt[y:y+c.shape[0],x:x+c.shape[1]]=c
        keys[i]=np.stack([(x+u+3.5)/width,(y+v+3.5)/height],axis=-1)
    return keys,quilt

def attach(objects,src,name):
    g=name=='Reg'
    chart,swatch=arrange(src)
    base=paint_image('Palette • field colours',swatch)
    mask=paint_image('Face • tags' if g else 'Face • complexion',head(g))
    irises=paint_image('Eye • amber' if g else 'Eye • forest',eye(g))
    glass=paint_image('Crystal • violet' if g else 'Headlamp • quartz',instrument(g))
    done=set()
    for j,(ob,o) in enumerate(zip(objects,src)):
        m=ob.data
        k=o['kind']
        material=m.materials[0]
        tree=material.node_tree
        bs=tree.nodes.get('Principled BSDF')
        if k==50:
            material.diffuse_color=(.65,.77,.86,.028)
            bs.inputs['Alpha'].default_value=.035
            bs.inputs['Roughness'].default_value=.14
            # The transparent surface would be solid in Workbench. Only
            # hide this object in the default solid view, not in the export.
            ob.hide_set(True)
            continue
        if j in chart:
            pic=base
            uv=chart[j]
        else:
            if k in (42,43):
                pic=irises
                X,Y=o['uv'].T
                x=X-np.sign(X)*(44.75 if g else 43.56)
                loc=np.c_[.5+x/62.,.5-Y/60.]
            elif k in (47,49):
                pic=glass
                loc=.5+o['uv']*[.5,-.5]
            else:
                pic=mask
                X,Y,Z=o['p'].T
                a=.739*(abs(X)-67.46)-.674*(Z-72.29)
                b=Y-(364 if g else 344)-43.11
                v=.508*a+.861*b;u=(.861*a-.508*b)*(1.-.0008*v)
                # Keep the return side of the skull clear.
                u=np.where(Z<41,np.maximum(u,33.),u)
                v=np.where(Z<41,np.maximum(v,36.),v)
                loc=np.c_[.5+u/80.,.5-v/80.]
                loc=np.clip(loc,.018,.982)
            uv=loc[o['f'][:,::-1]]
        st=m.uv_layers.new(name='Atelier')
        st.data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
        m.uv_layers.active_index=len(m.uv_layers)-1
        st.active_render=True
        if k in done:continue
        done.add(k)
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=pic
        tex.interpolation='Linear'
        tex.extension='EXTEND'
        tex.location=(-480,-55)
        uvnode=tree.nodes.new('ShaderNodeUVMap');uvnode.uv_map="Atelier";uvnode.location=(-740,-55)
        tree.links.new(uvnode.outputs['UV'],tex.inputs['Vector'])
        if pic is not base:tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        if k in [42,43,47,49]:
            bs.inputs['Roughness'].default_value=.37
            bs.inputs['Specular IOR Level'].default_value=.1
            tree.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
            bs.inputs['Emission Strength'].default_value=.18
        if k in [48,13]:
            bs.inputs['Roughness'].default_value=.358
            bs.inputs['Metallic'].default_value=.26
        tree.nodes.active=tex
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene['model']=name
    scene['units']='m'
    scene['state']='Head proof / no body, unrigged'
    guide=bpy.data.texts.new('Read me • 头部校样')
    guide.write('''头部校样  /  CARAVAN

初始视图使用工作室纹理预览，贴图随文件内置。正式色彩以 Unity 的相机与灯光为准。
Palette 和 Brush 为导出层，Atelier 为 Blender 辅助预览。眼部与口部保留 Blink / Speak 形态键。
按集合选择额发、后发、帽盔、饰件与眼镜。隐藏 09、10 可检查帽内。Free hair 形态键为摘帽后的发束。
透明镜片在实体模式中会挡眼，只有莉可的透明片在默认视口隐藏，Alt + H 可以恢复。
本文件只有头部，短颈供接合定位用。文件不含角色全身或正式绑定。''')
