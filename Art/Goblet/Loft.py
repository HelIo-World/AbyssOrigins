"""Open the glade to distant views. A companion to the original fig trees.
Run in Blender background. No edits to the creek bed or its baked visibility.
"""
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Workshop as W
from Swale import *
import Giant

NAME='HighCanopy'
OUTDOOR=PROJECT/'Assets'/'Resources'/'Reach'
def high_fan(s,p,r,h,a,seed):
    # The high pads read from below. Break up the heavy lower edge with
    # drooping stems, rather than enlarging the leaves on the near tree.
    from Foliage import sprays
    start=len(data)
    crown(s,p,r,.844*h,a,seed)
    skew=.891+.116*sin(1.34*seed)
    turn=rot_y(a)@rot_x(.089*sin(seed))
    for obj in data[start:]:
        pos=space(obj)
        if obj['name'] in ('Shingled blades','Fresh growth and moss','Hanging fronds'):
            q=pos.reshape(-1,4,3)
            q[:,1:]=q[:,:1]+(q[:,1:]-q[:,:1])*.796
        # Pull the whole pad into one lopsided spray, including its leaves.
        local=(pos-p)@turn
        local[:,1]+=.137*local[:,0]+.09*local[:,2]
        local[:,2]*=skew
        obj['p']=native(local@turn.T+p)
    fringe=[]
    for j in range(7):
        k=seed+j*2.37
        n=turn@arm(k);w=turn@side(k)
        head=p+.53*r*n-UP*h*.294
        distance=.52+.233*sin(2.3*k)
        end=head+(.24*r*n+.26*r*w*cos(k))-UP*(.379*h+r*distance)
        t=np.linspace(0.,1.,5)
        stem=mix(head,end,t[:,None])+.139*r*(np.sin(pi*t)[:,None])*(n+w*.59)
        s.stroke('Hanging rootlet',stem,r*(.022-.017*t),'3c522e',BARK,3,1)
        for m in range(5):
            u=m*.19+.059
            q=at(stem[:,None,:],u,.0)
            direction=n*.59+w*(-1 if m%2 else 1)
            length=(.206+.054*sin(3.53*m+k)-.05*u)*r
            point0=q+length*(direction*.489-UP)
            fringe.append((q,point0,length*.193,w+.411*n,length*.203*direction,
                           col('1e4035'),hue('386033','94b953',.487+.313*sin(k+m))))
    sprays(s,'Trailing fan leaves',fringe,True,.39)

def fluting(s,locus,phase):
    # Sleeves of climbing roots follow the actual, corrugated source mesh.
    # Distribute in clumps, exposing the inner bark between adjacent sleeves.
    from Foliage import sprays
    p=locus
    start=np.argmax(p[:,:,1].min(axis=1)>9.8)/(len(p)-1)
    if not .02<start<.91:raise ValueError(s.group)
    leaves=[]
    for j in range(9):
        u0=start+(.04+.05*cos(phase+j*3.13))*(1-start)
        a=phase+j*.381966011
        seed=j*2.399+phase
        k=np.linspace(0.,1.,19)
        u=u0+k*(1-u0)
        b=a-.031*np.sin(5.4*k+seed)+.087*k
        q,n=bark_normal(locus,u,b)
        width=(.25+.143*cos(seed)+.115*np.sin(k*5.+a)**2)*(.19+.94*np.sin(pi*k)**.611)
        path=q-n*(width*.31+.051)[:,None]
        s.stroke('High climbing root',path,width,hue('3d432e','467344',.39+.268*cos(seed)),BARK,5,1)
        for h in range(1,15,3):
            if (j*7+h)%5==1:continue
            pt=q[h];normal=n[h]
            axis=unit(np.cross(normal,UP))
            size=.52+.314*cos(3.41*h+seed)+.237*(width[h]+.26)
            for m in range(8):
                a0=m*2.399+seed
                direction=normal+.91*axis*sin(a0)-UP*(.772+.927*cos(a0))
                h0=pt-normal*.087
                tip=h0+direction*size*.707
                leaves.append((h0,tip,size*.183,axis+.473*normal+.266*UP,
                               size*(.346*normal+.206*UP),col('1c382b'),
                               hue('47743b','91ad48',.61+.348*sin(a0))))
            if j%3==2 and h>2:
                chain(s,pt,1.7*size,seed+h,.82,True)
    sprays(s,'Leaf sheaths',leaves,True,.38)

def supports():
    import Reach
    v,f=Reach.binary('Vale')
    first=0
    result={}
    for end,_,tag in json.loads((ROOT.parent/'Vale-sets.json').read_text('utf8')):
        if tag in Giant.KNOTS:
            ids=f[first:end]
            result[tag]=v['position'][ids.min():ids.max()+1].astype(float).reshape(-1,61,3)
        first=end
    return result

def fork(s,core,angle,span,rise,radius,seed,extent,brow):
    # Fork through the old core, then turn up toward a side window.
    A=arm(angle); B=side(angle)
    def p(d,h,k):
        return core+A*span*d+UP*rise*h+B*span*k
    q=p(1,1,.143*sin(seed))
    m=p(.71,.414,.183*sin(seed+.57))
    low=p(.389,.061,.039*sin(seed-.5))
    w=p(.846,.773,.138*sin(seed+.67))
    wood(s,[[*(core-UP*radius*1.23),radius],[*low,radius*1.024],[*m,.725*radius],
            [*w,.45*radius],[*q,.213*radius]],seed,2,.845,1.)
    high_fan(s,q,extent,brow,angle+1.13,seed+.43)
    if radius>.713:
        a=angle+1.13+sin(seed*.3)*.48
        v0=m+arm(a)*span*.23+UP*rise*.177
        v1=m+arm(a)*span*.418+UP*rise*.496
        wood(s,[[*m,.47*radius],[*v0,.311*radius],[*v1,.134*radius]],seed+1.,1,.41,1.)
        high_fan(s,v1,extent*.574,brow*.741,a+.791,seed+3.23)
        if seed>12:
            veil(s,q,v1,span*.292,seed+4.,1.67,True)
    return m

def canopy():
    s=Quarry(True,17)
    # A different lean into each opening. The eastern crowns catch the sun
    # above the stone steps; keep the well itself open to the sky.
    openings={'spring':(-1.9,1.148),'nave':(.07,1.224),'apse':(.636,1.063),
        'witness':(-1.617,1.065),'arch':(-.683,.964),'near':(-1.882,1.172),
        'east':(1.156,1.186),'hinge':(-2.863,.97)}
    supports_by_name=supports()
    for j,(name,guide) in enumerate(Giant.KNOTS.items()):
        a,scale=openings[name]
        s.group=str(40+j)+' '+name.title()+' • overstory'
        phase=2.79+j*3.5
        fluting(s,supports_by_name[name],phase)
        path=spline(guide,9)
        top=path[-1,:3]
        radius=max(path[-1,3:])
        # An irregular windward shelf hides the old flat section. The stem
        # continues through this shelf to a lighter tilted crown.
        center=top-UP*.73+arm(a+.55)*.37
        high_fan(s,center,radius*1.803,radius*.889,a+.31,phase)
        q=top+UP*(3.497+1.36*sin(phase))+arm(a-.57)*3.9
        wood(s,[[*(top-UP*2.),radius*.767],[*(top+arm(a)*.679+UP),radius*.646],
            [*(mix(center,q,.65)+arm(a-.136)*.831),radius*.412],[*q,.78]],phase+.3,2)
        high_fan(s,q,5.51*scale,2.51+.46*cos(phase),a-.791,phase+.2)
        def base(h):return path[np.argmin(abs(path[:,1]-h)),:3]
        for i in range(3):
            h=top[1]*[.776,.628,.484][i]+1.176*cos(phase+i*2.491)
            b=a+[-.81,1.12,-.2][i]+.6*sin(1.273*phase+i)
            r=(10.411-i*1.424)*scale+.933*sin(phase+i)
            fork(s,base(h),b,r,4.86+.896*sin(i+phase)-.62*i,
                 [1.501,1.052,.694][i],phase+1.347*i+1,
                 (4.89-.796*i)*scale,2.816-.58*i)
        if name in ('near','witness','hinge','east','spring'):
            h={'near':12.7,'witness':11.6,'hinge':12.9,'east':12.4,'spring':13.6}[name]
            fork(s,base(h),a+.646,5.76,2.61,.629,phase+14.267,2.591,1.413)
    s.group='49 Curtains of the upper glade'
    def knot(name,y):
        p=spline(Giant.KNOTS[name],15)
        return p[np.argmin(abs(p[:,1]-y)),:3]
    # Trailing side roots in small groups with gaps; deepest curve stays
    # high above the glade. Both ends sit inside the supporting trunks.
    for j,(name,h,other,k,drop) in enumerate([
        ('spring',21.75,'witness',16.9,4.4),('near',17.32,'witness',15.2,2.54),
        ('near',20.18,'hinge',16.24,5.7),('hinge',22.4,'east',16.53,5.21),
        ('apse',18.6,'east',20.51,6.038),('nave',22.4,'arch',19.783,2.99)]):
        dense=Quarry(False,37+j)
        dense.group=s.group
        p=knot(name,h);q=knot(other,k)
        veil(dense,p,q,drop,4.177+j,1.746,True)
        veil(s,p+UP*.886,q-side(j)*.31,drop*1.352,8.553+j,1.17,True)

def main():
    W.setup()
    canopy()
    parts=list(data)
    count,size=W.check(parts)
    if size>152000:raise ValueError('Canopy budget')
    xyz=np.vstack([W.space(o) for o in parts])
    if xyz[:,1].min()<6.5:raise ValueError('Low canopy')
    W.contacts(parts,2.3,8)
    Form.OUT=OUTDOOR
    blend=ROOT/(NAME+'.blend')
    stamp=ROOT/(NAME+'.json')
    if blend.exists() and (not stamp.exists() or json.loads(stamp.read_text('utf8'))['sha256']!=W.hash_file(blend)):
        raise ValueError('Master changed in Blender. Preserve those edits.')
    meta=Form.export(NAME,parts)
    W.store(NAME,parts,True)
    stamp.write_text(json.dumps(dict(meta,sha256=W.hash_file(blend)),indent=2)+'\n','utf8')
if __name__=='__main__':main()
