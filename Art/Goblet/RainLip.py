"""Waterline, bark and the low moss shelves of a rain-catching vine.
The walkable disc ends at 9.11. The two handholds are cut back into the wet
outer skin. All growth, water and wood share one irregular shoreline.
"""
from Calyx import *
from Sprigs import crozier

class RainLip:
    def notch(self,a):
        # The grip can pivot by 12 degrees. Keep the outer lip low across
        # the entire sweep, without shaving a straight corridor into the moss.
        if not self.walk:return np.zeros_like(a)
        return 1.-soft(.217,.34,np.abs(np.sin(a)))

    def waterline(self,a):
        # Scalloped inner edge. Leave the central foot disc immersed.
        b=a+.73*self.seed
        u=10.012+.15*np.sin(9*b+.97*np.cos(3*b))+.113*np.cos(19*b)+.087*np.sin(33*b+np.sin(7*b))
        u+=.047*np.cos(59*b+.6*np.sin(21*b))+.041*np.sin(87*b)
        if self.walk:
            u=mix(u,10.214+.078*np.sin(23*a)+.068*np.cos(39*a)+.039*np.sin(66*a),
                    self.mouth(a))
        return mix(u,10.14,self.overflow(a))

    def crown(self,a,t):
        # t runs out from the waterline across the cambium to the rim.
        # The breaks in the raised shell align with the water chutes.
        a,t=np.broadcast_arrays(a,t)
        edge=self.waterline(a)
        r=edge+(10.983-edge)*t
        b=a+self.seed
        folded=b+.034*np.sin(6*a+self.seed)+.035*t
        lobe=.5+.5*np.cos(17*folded+.91*np.sin(11*b))
        split=.5+.5*np.sin(45*folded+2.*np.sin(4*a)+.81*t)
        dew=.5+.5*np.cos(87*b-4.1*t+1.75*np.sin(12*b))
        shoulder=.21+.088*np.sin(8*b)+.078*lobe+.029*np.cos(24*b)+.041*split
        section=(1.-np.maximum(0.,1.-t)**4.7)*(1.-.61*t**5.8)
        h=(shoulder+.048*dew+.049*split+.031*np.sin(15*t+11*b))*section
        h-=.067*(1.-lobe)**4*section+.031*soft(.73,.95,t)
        hand=np.sin(pi*t)**1.57
        low=(.018+.021*split+.012*dew)*section
        low+=hand*(.014+.071*split*split+.036*lobe+.026*dew)
        h=mix(h,low,self.notch(a))
        # Keep a little raw bark exposed under the fingers, even where the
        # moss breaks. Use the outer span for the grip at 11.39 local metres.
        h+=.021*soft(.24,.91,t)*self.notch(a)
        h=mix(h,-.072-.029*t,self.overflow(a))
        p=self.shape(a,r,0.)
        p[...,1]=h-.0065
        return p

    def crown_profile(self,f,a,p,paint):
        # Reuse the original trunk all the way to the lower roll of bark.
        # From here on a denser section rolls over the rim and under water.
        end=(len(self.core)-1)*self.n(2,1)+1
        root_a=a
        if not self.far:
            a=np.linspace(.0,TAU,root_a.size*2,endpoint=False)[None,:]
        t=np.array([1.,.95,.865,.763,.653,.552,.446,.34,.25,.18,.121,.073,.034,0.]
                   if not self.far else [1.,.82,.53,.23,.08,0.])[:,None]
        crest=self.crown(a,t)
        base=p[:end]
        # Three muted growth bands under the ledge, with dark seams at
        # the flutes and patches of moss spilling over the bark.
        fld=np.cos(17*(root_a+self.seed)+.674*np.sin(5*root_a)+.52*base[...,1])
        bark=hue('292c2b','6a5740',.446+.29*fld+.189*np.sin(53*root_a+.61*base[...,1]))
        bark=hue(bark,'364f3a',.55*soft(.0,.8,np.cos(12*(root_a+self.seed))+.36*fld))
        u=a+self.seed
        foot=soft(7.24,10.7,f[:end,1:2])
        rind=mix(paint[:end],bark,foot[...,None])
        moss=.43+.25*np.sin(13*u+1.7*t)+.156*np.cos(32*u-5.31*t)+.143*np.cos(77*a)+.092*np.sin(29*t+6*u)
        green=hue('28473b','88a150',moss)
        sec=hue('322e26','836442',.439+.288*np.cos(26*u-2.92*t)+.09*np.cos(83*a+4.*t))
        amount=soft(.27,.74,moss+.26-.4*self.notch(a))*(1.-.58*soft(.82,1.,t))
        bank=mix(sec,green,amount[...,None])
        bank=hue('233e36',bank,soft(-.01,.166,crest[...,1])*.74+.26*soft(.0,.41,t))
        bank=hue(bank,'455734',self.notch(a)*(.26+.173*np.sin(t*16+42*u)))
        bank=hue(bank,'416840',self.notch(a)*(.53+.32*np.cos(21*u+6*t))*(1.-t))
        # Near-shore ground extends beneath the opaque water. Its deepest
        # row is hidden well inward of all grip and spillway angles.
        r=self.waterline(a)
        bed=self.shape(a,r*np.array([.966,.835,.001])[:,None],0.)
        bed[...,1]=np.array([-.19,-.378,-.678])[:,None]
        rim=np.vstack((crest,bed))
        tint=np.vstack((bank,colors('244332',bed)))
        if self.far:
            self.mesh('Wet cambium',np.vstack((base,rim)),np.vstack((rind,tint)),SHELL,loop=True,weight=-2.5)
            return
        # The old stalk meets the finer lip at a welded 1:2 transition.
        # No T-junction at the silhouette, and no new loops down the trunk.
        n=root_a.size
        off=n*end
        j=np.arange(n)
        lo=off-n+j
        hi=off+2*j
        nxt=np.roll(lo,-1)
        join=np.vstack((np.stack([lo,nxt,hi+1],1),np.stack([lo,hi+1,hi],1),
                        np.stack([nxt,np.roll(hi,-1),hi+1],1)))
        faces=np.vstack([triangles(quads(end,n,True)),join,off+triangles(quads(len(rim),2*n,True))])
        def combine(v,w):return np.vstack((v.reshape(-1,3),w.reshape(-1,3)))
        addmesh('Wet cambium',combine(base,rim),faces,combine(rind,tint),SHELL,self.group,weight=-2.5)

    def collector(self):
        # Vertex UV.x stores the actual bank distance. This lets the
        # painted meniscus follow a meandering shore rather than a circle.
        self.group='08 Rain pool'
        n=self.bank_sides()*(1 if self.far else 2)
        a=np.linspace(.0,TAU,n,endpoint=False)[None,:]
        end=self.waterline(a)
        r=np.vstack((np.broadcast_to(np.linspace(.003,8.84,self.n(11,4))[:,None],
                                      (self.n(11,4),n)),
                     mix(8.84,end,np.array([.53,.86,.97])[:,None] if not self.far else .72),
                     end,end+(.088 if not self.far else .205)+.74*self.overflow(a)))
        p=self.shape(a,r,0.)
        p[...,1]=-.004
        x=p[...,0];z=p[...,2]
        green=.16+.513*soft(2.,9.7,r)+.172*field(x,z,.53)+.191*field(x,z,1.07,12.)
        c=hue('357766','93caab',green)
        c=hue(c,'294f42',.49*(1.-soft(-.16,.641,end-r)))
        self.mesh('Collector',p,c,POND,loop=True,st=curve_uv(end-r,1.-self.overflow(a)),
                  weight=1. if self.walk else .0)

    def moss(self):
        """Banked shelves at unequal heights, radially grooved bark beneath."""
        self.group='06 Rind and peat'
        rng=np.random.default_rng(313+int(self.seed*120))
        count=47
        for i in range(count):
            a=(i+rng.uniform(-.36,.36))*TAU/count+.177*self.seed
            if self.overflow(a)>.001:continue
            large=1.-self.notch(a)
            length=rng.uniform(.036,.094)
            height=rng.uniform(.092,.19)*(.56+.44*large)
            centre=rng.uniform(.29,.68)
            width=rng.uniform(.245,.422)
            if self.far and i%2:continue
            # Patches grow across the folds in the wood. Bury all four edges
            # and leave a few dark, split bark steps visible between cushions.
            layers=2 if not self.far and i%4!=1 else 1
            for k in range(layers):
                u=np.linspace(-1,1,self.n(10,5) if not k else 6)[None,:]
                t=np.linspace(-1,1,self.n(7,4) if not k else 5)[:,None]
                d=centre if not k else .75 if centre<.5 else .276
                spread=width if not k else .206
                v=d+t*min(d-.018,1.-d,spread)*(.93+.049*np.sin(4*u+i))
                angle=a+length*(u*(1. if not k else .654)+t*.183+.36*k)
                l=soft(.0,.43,(1.-t*t)*(1.-u*u))**.5
                p=self.crown(angle,v)
                head=.48+.21*np.cos(13*u+2.13*t+i)+.13*np.cos(t*9+6*u)+.16*np.sin(5*u-1.2*t)
                gain=l*(.65+.68*head)
                p[...,1]+=height*(1.-.29*k)*gain*(1.-self.overflow(angle))-.040
                tint=hue('1e3931','718d46' if i%3 else '739759',.15+gain*.74+.13*np.sin(i*1.79))
                tint=hue(tint,'9b964a',.26*head*l*(i%5==0))
                self.mesh('Cushion grove',p,tint,MOSS,weight=-2.5)
            if self.far:continue
            # A bevelled outer scale dips down into the flared stalk.
            z=np.linspace(0.,1.,8)[:,None]
            u=np.linspace(-1.,1.,7)[None,:]
            t=a+length*(u*.95+.31*np.sin(i*5.41)*z-.36*z*z)
            s=z**1.21*(.872+.427*np.sin(i*2.23)**2-.291*u*u)
            y=-s+.065
            d=self.taper(np.minimum(-.156,y))+.117*(1-u*u)*np.sin(pi*z)**.55
            p=self.shape(t,d,y)
            attach=self.crown(t,.89+.036*u)
            p=mix(attach-.038*UP,p,soft(0.,.37,z)[...,None])
            pout=point(np.sin(t),.0,np.cos(t))
            flute=.5+.5*np.cos(3.3*pi*u+.917*z+i)
            p+=pout*(.043*flute-.045*u*u+np.sin(pi*z)*.047-.139*z**7)[...,None]
            tint=hue('282926','705339',.24+.22*np.sin(i)+.38*flute)
            tint=hue(tint,'3a5536',(1.-soft(.04,.55,z))*(.61+.33*flute))
            self.mesh('Peeling outer bark',p,tint,SHELL,weight=-2.5)
        # The assembled bank is asymmetric. Raycast once per planting
        # point during baking so small leaves emerge from the peat.
        from mathutils.bvhtree import BVHTree
        parts=[o for o in data if o['group']==self.group or o['name']=='Wet cambium']
        start=np.cumsum([0]+[len(o['p']) for o in parts])
        verts=np.vstack([space(o) for o in parts])
        faces=np.vstack([triangles(o['f'])+j for j,o in zip(start,parts)])
        self.bank_tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
        if self.far or not self.walk:return
        # Low, braided root ridges in the two grip channels, visible from
        # the party camera. Tips die into the bark short of the water.
        for axis in (0.,pi):
            for j in range(11):
                a=axis-.249+.045*j+rng.uniform(-.007,.007)
                t=np.linspace(0.,1.,13)
                angle=a+.011*np.sin(4.3*t+axis+2.1*j)+.032*t
                p=self.crown(angle,.056+.934*t)
                radius=rng.uniform(.024,.041)*(.054+np.sin(t*pi)**.84)
                p[:,1]-=.021+.007*np.cos(t*8)
                self.pipe('Weathered hold',np.column_stack((p,radius*1.38,radius*.74)),
                          ['3d3929','574c31','504731','393829'][j%4],SHELL,5,1,
                          axis=side(a),rough=.105)
            # Islands on the inside shoulder break up the compressed bank.
            # Keep the outboard strip clear for a hand reaching the edge.
            for j in range(8):
                a=axis-.232+.065*j+rng.uniform(-.018,.018)
                p=self.settle(a,rng.uniform(.12,.43))-.027*UP
                for k in range(7):
                    angle=a+2.39*k
                    reach=rng.uniform(.091,.223)
                    self.blade('Bog star',p,p+reach*arm(angle)+rng.uniform(.069,.18)*UP,
                       .04+reach*.083,side(angle),'173833','8fbc70' if j%3 else 'a7b249',
                       bend=UP*.067,steps=6,cols=3,phase=k,reach=.61,roll=.28,weight=.32)
                if j not in (0,5,6):continue
                for k in range(3):
                    start=p+.041*k*side(a)
                    tip=start+UP*rng.uniform(.135,.243)+.049*arm(a-1.)
                    self.stroke('Amber spore',np.stack([start,.5*(tip+start)+.019*arm(a),tip]),
                        [.007,.005,.003],'628149',LEAF,4,2)
                    self.orb('Early seed',tip,(.013,.023,.012),'ecd483',LEAF,6,4)

    def settle(self,a,t):
        """Plant on the highest moss pad at this spot, including overlap."""
        p=self.crown(a,t)
        for q in p.reshape(-1,3):
            hit=self.bank_tree.ray_cast((q[0],1.8,q[2]),(0.,-1.,0.),2.05)[0]
            if hit is not None:q[1]=hit.y
        return p

    def fronds(self):
        self.group='06 Shore clumps'
        # Rushes collect in the folds. Low rosettes come down to the water.
        sites=49
        for i in range(sites):
            rng=np.random.default_rng(553+i*237+int(12*self.seed))
            a=(i+rng.uniform(-.386,.386))*TAU/sites+.115*self.seed
            if self.overflow(a)>.025:continue
            f=arm(a);w=side(a)
            lean=(-1 if i%3 else 1)
            high=1.-self.notch(a)
            phase=.45+.55*high
            d=rng.uniform(.26,.811)
            if i%5==1:d=.124
            p=self.settle(a,d)
            p[1]-=.024
            size=(.59+.5*rng.random())*phase
            dark=['183e32','213831','213f39','1d4235'][i%4]
            light=['80ad63','b3b965','7cae7e','749b49','6da068'][i%5]
            if (i%5==2 or i in (2,3,21,27,46)) and high>.68:
                h=rng.uniform(.437,.786)
                # Characteristic fiddleheads in pairs, opening out to
                # opposite sides. Keep them clear of the low hand holds.
                crozier(self,p,a+lean*1.27,h,.173*h,1.313,dark,'96ad57',True)
                if not self.far and i%3:
                    crozier(self,p+.092*lean*w,a-lean*1.16,.62*h,.112*h,1.19,dark,'859844',True)
            for j in range(self.n(8,3)):
                theta=a+2.399963*j
                reach=rng.uniform(.173,.38)*size
                v=arm(theta)
                tip=p+reach*(v+UP*rng.uniform(.22,1.27))
                self.blade('Spoonleaf',p,tip,reach*rng.uniform(.115,.263),
                    side(theta),dark,light,bend=UP*reach*.339+side(theta)*reach*.161*sin(j),
                    roll=.32,steps=self.n(7,3),cols=self.n(3,2),reach=.82,phase=theta,weight=.31)
            if self.far:continue
            if i%3==0 and high>.51:
                # Narrow fern fans and young curled leaflets.
                t=np.linspace(.0,1.,9)
                span=size*.706
                run=norm(lean*w-.65*f)
                cross=np.cross(UP,run)
                path=p+span*(t[:,None]*run+UP*(t*.41+.427*np.sin(pi*t))[:,None])
                self.stroke('Fern vein',path,(1.05-t)*.014,'527343',LEAF,4,1)
                for k in range(1,8):
                    for sign in (-1.,1.):
                        length=span*.28*sin(pi*t[k])**.674
                        tip=path[k]+length*(sign*cross+.71*run+UP*(.9-t[k]))
                        self.blade('Pinna',path[k],tip,length*.26,run,
                         dark,light,bend=UP*length*.227,roll=.39,
                         steps=4,cols=3,phase=k+sign,weight=.23)
            if i%5 in (0,4) and high>.3:
                # Pale spore stalks are a small warm accent in the shade.
                for j in range(3):
                    start=p+.054*j*w
                    h=rng.uniform(.31,.635)*size
                    tip=start+h*(UP+.236*f+lean*rng.uniform(.14,.48)*w)
                    self.stroke('Rush',np.stack([start,.5*(start+tip)-.054*w,tip]),
                                [.009,.008,.006],'758049',LEAF,4,2)
                    self.orb('Spore head',tip,(.018,.051,.019),'dbb769' if j else 'e4d897',
                             LEAF,6,4,frame=rot_y(a)@rot_z(-.39*lean),ruffle=.084)
            if i%2==0:
                # Pendants hang over the outer bark in loose sprays.
                if high<.86:continue
                start=self.settle(a,.856)-.071*UP
                count=int(rng.integers(3,8))
                for k in range(count):
                    length=rng.uniform(.294,.929)
                    tip=start+f*(.37+.094*sin(i+k*3.1))+w*lean*(k-count*.5)*.164-UP*length
                    self.blade('Dripping blade',start,tip,rng.uniform(.029,.074),
                        w,dark,'6f9049',bend=UP*.207+f*rng.uniform(.137,.326)+w*.097*cos(i+k),roll=.34,
                        reach=.79,steps=8,cols=3,phase=i*.427+k,weight=.24)
                if i%3!=0 or high<.8:continue
                # A thin, arcing vine with alternating paired leaves.
                t=np.linspace(.0,1.,13)
                p0=start+f*(.457+.141*cos(i))
                length=rng.uniform(.83,1.79)
                twig=p0+f*(.131*np.sin(t*3.6))[:,None]+w*(.126*np.sin(5.4*t))[:,None]-UP*(t*length)[:,None]
                twig[0]=start;twig[1]=(start+p0)*.5+.037*UP
                self.stroke('Drooping stem',twig,.016-.012*t,'385337',LEAF,4,1)
                for j in range(1,12):
                    tip=twig[j]+(-1)**j*w*rng.uniform(.064,.199)+.075*f-UP*.145
                    self.blade('Teardrop',twig[j],tip,.061-.031*t[j],w,
                               dark,light,bend=.033*UP+.036*f,roll=.29,steps=5,cols=3,reach=.7,phase=i+j)

    def groundcover(self):
        """Brushy clusters in the fissures, spaced out on the approach."""
        rng=np.random.default_rng(9473+int(789*self.seed))
        n=self.n(482,52)
        a=np.arange(n)*2.399963+rng.uniform(-.031,.031,n)
        d=rng.uniform(.025,.985,n)
        keep=(self.overflow(a)<.021)&(rng.random(n)<.69+.21*np.sin(21*a)+.18*np.cos(12*a-4*d))
        a,d=a[keep],d[keep]
        n=len(a)
        count=self.n(8,3)
        a=np.repeat(a,count)+rng.normal(.0,.0081,n*count)
        d=np.clip(np.repeat(d,count)+rng.normal(.0,.081,n*count),.017,.988)
        n=len(a)
        grip=self.notch(a)
        # Leave the narrow hand sweep clear of taller tufts.
        d=np.where((grip>.65)&(d>.64),.62*d,d)
        p=self.settle(a,d)
        p[:,1]-=.024
        orient=np.repeat(rng.uniform(0,TAU,n//count),count)+rng.normal(0.,1.044,n)
        q=point(np.cos(orient),.0,np.sin(orient))
        sideways=point(np.sin(orient),.0,-np.cos(orient))
        h=rng.uniform(.082,.272,n)*(.79+.24*np.sin(31*a)+.171*np.sin(23*a-4*d))
        h=h*(1.-.46*grip)+.063
        w=rng.uniform(.009,.024,n)*(1.-.35*grip)
        steps=self.n(4,3)
        t=np.linspace(.0,1.,steps)[None,:,None]
        b=(1.-.967*t**1.68)*w[:,None,None]*sideways[:,None,:]
        m=p[:,None,:]+h[:,None,None]*(UP*(t-.13*t*t*t)+t*t*q[:,None,:]*.657)
        m+=.02*np.sin(pi*t)*np.sin(4*a*7.41)[:,None,None]*sideways[:,None,:]
        pos=np.stack([m+b,m-b],axis=2)
        shade=.124+.71*t[:,:,0]+.13*np.sin(47*a[:,None])+.156*np.sin(a[:,None]*16.86)
        c=hue('1a342b','92ad59',shade)[:,:,None,:]
        c+=np.array([4.,6.,13.])*np.cos(7*a)[:,None,None,None]
        c=np.broadcast_to(c,pos.shape)
        st=np.stack([np.broadcast_to(np.array([-.91,.91]),pos.shape[:-1]),np.broadcast_to(t,pos.shape[:-1])],axis=-1)
        faces=quads(steps,2)[None]+np.arange(n)[:,None,None]*steps*2
        nr=norm(np.cross(-sideways,q*.45+UP))
        addmesh('Bankside sedge',pos,faces.reshape(-1,4),c,LEAF,self.group,st=st,
                n=np.broadcast_to(nr[:,None,None,:],pos.shape),weight=.297)

    def rosettes(self):
        # Small rim-hugging leaves, gathered in rafts where the pools are calm.
        if self.far:return
        self.group='08 Floating leaves'
        rng=np.random.default_rng(243)
        for i in range(23):
            a=i*2.399963+.238*self.seed
            if self.overflow(a)>.01:continue
            d=self.waterline(a)-rng.uniform(.148,.351)
            p=self.shape(a,d,.0)
            for k in range(5 if i%2 else 3):
                t=np.linspace(.019,1.,6)[:,None]
                u=np.linspace(-1.,1.,5)[None,:]
                angle=a+k*2.399
                r=rng.uniform(.043,.157)
                if k>2:r*=.78
                point0=p+r*(arm(angle)*t[...,None]+side(angle)*(.31*u*(.003+np.sin(t*pi))**.527)[...,None])
                point0[...,1]=.002+.009*t*t+.004*u*u+.001*k
                tint=hue('233d32','8eaf66',.014+.72*t+.122*u+.123*np.sin(i))
                self.mesh('Drifting leaf',point0,tint,LEAF,st=curve_uv(u,t))
