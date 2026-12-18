"""Parametric, error-bounded reduction. Preserve face, hem junctions, and the
baked data carried by each selected vertex. No generated intermediary rig."""
from Form import *
def reduced(profile,closed,tol,minimum):
    # profile: along the axis x all other sections x XYZ. Drop a section
    # only if all original sample points remain within the geometric budget.
    n=len(profile)
    if n<=minimum:return np.arange(n)
    a=profile if not closed else np.concatenate((profile,profile[:1]))
    end=len(a)-1
    if closed:minimum+=1
    # Use arc-length interpolation to evaluate non-uniform knot spacings.
    d=np.mean(np.linalg.norm(np.diff(a,axis=0),axis=-1),axis=1)
    u=np.r_[0,np.cumsum(np.maximum(d,.0001))]
    keep=set(np.linspace(0,end,minimum).round().astype(int))
    pending=list(zip(sorted(keep)[:-1],sorted(keep)[1:]))
    while pending:
        x,z=pending.pop()
        if z-x<2:continue
        f=(u[x+1:z]-u[x])/(u[z]-u[x])
        v=a[x]+f[:,None,None]*(a[z]-a[x])
        e=np.sum(np.square(v-a[x+1:z]),-1).max(1)
        k=np.argmax(e)
        if e[k]>tol*tol:
            j=x+1+k;keep.add(j)
            pending.extend(((x,j),(j,z)))
    if closed:keep.remove(end)
    return np.array(sorted(keep))
def decimate(src,level):
    out=[]
    for o in src:
        kind=o['kind']
        small=o['name'].startswith(('Backstitch','Wear at hem','Leather • worn crease','Ear • fine hairs','Faint dart','Claw shine'))
        if level==1 and small:continue
        if 'layout' not in o or kind==20 or o['group'].startswith(('12','11','01')):
            out.append(o);continue
        h,w,xcycle,ycycle=o['layout']
        original=quads(h,w,xcycle,ycycle)
        rev=np.array_equal(o['f'],original[:,::-1])
        if not rev and not np.array_equal(o['f'],original):
            out.append(o);continue
        p=o['p'].reshape(h,w,3)
        tolerance=(.798,1.87)[level]
        if kind in (7,8,10,13):tolerance*=.729
        if kind in (2,3,9):tolerance*=1.039
        tab=o['group'].startswith('07') and not xcycle
        leg=o['name'].startswith(('Trousers • upper','Leg wrap • lower'))
        if not xcycle and not tab and not leg:
            # Panels share their boundary samples with separately painted
            # linings. Don't open cracks along the edge of a leather tab.
            out.append(o);continue
        if tab:
            # Tie the four walls of each rolled tab to the same knot set.
            def panel(size):
                if size!=8:return np.arange(size)
                return np.array([0,1,3,5,6,7] if level==0 else [0,1,4,6,7])
            I=panel(h);J=panel(w)
        elif o['name'].startswith('Soft arm'):
            # The bending surface needs longitudinal loops even where straight at rest.
            I=np.unique(np.r_[0:h:(2+level),h-1,4:64:4])
            # Each shoulder is an exact 36-point mate to the torso.
            J=np.arange(w)
        elif leg:
            I=reduced(p,False,tolerance,3)
            J=np.unique(np.r_[0:w:(2+level),w-1])
        else:
            thin=(np.mean(o['ink'])==0. and kind!=20)
            I=reduced(p,ycycle,tolerance,4 if ycycle else 2)
            J=reduced(np.swapaxes(p,0,1),xcycle,tolerance,3 if level==1 or thin else 4)
        f=quads(len(I),len(J),xcycle,ycycle)
        idx=np.arange(len(o['p'])).reshape(h,w)[I,:][:,J].ravel()
        obj=o.copy()
        for name in ['p','c','uv','aux']:obj[name]=o[name][idx].copy()
        if np.ndim(o['ink'])>0:obj['ink']=np.asarray(o['ink']).reshape(-1)[idx].copy()
        obj['n']=normalise(o)[idx].copy()
        obj['f']=f[:,::-1] if rev else f
        obj['layout']=(len(I),len(J),xcycle,ycycle)
        assert obj['f'].max()<len(idx)
        out.append(obj)
    return out
def generate(src):
    counts=[]
    for level,name in enumerate(['TravelerWalk','TravelerHill']):
        crop=decimate(src,level)
        counts.append(export(name,crop))
    (D/'TravelerLevels.json').write_text(json.dumps(counts,indent=2))

