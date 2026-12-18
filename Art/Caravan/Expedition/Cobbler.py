from Tailor import *
def shoe(b):
    A.use('30 • Boots','foot'+str(b))
    yaw=.101*b-.029
    c=cos(yaw);s=sin(yaw);X=b*61.+1.3;Y=-6-13*b
    def place(p):
        x,y,z=np.moveaxis(np.asarray(p),-1,0)
        return cols(x*c+y*s+X,y*c-x*s+Y,z)
    a=np.linspace(0,2*pi,40,endpoint=False)
    def skin(t,x,y,z):
        # heel cut and instep
        x*=1.-.137*smooth(11,-62,y)-.057*np.exp(-((y+2)/26.)**2)
        x-=b*3.36*np.exp(-((y+9)/29.)**2)*smooth(-29,25,b*x)
        return place(cols(x,y,z))
    def sole(t,z,w,d,h=39.6):
        u=ss(t,.736);v=cc(t,.747)
        y=h+d*v
        ang=(2.+3.8*smooth(105,141,y))*smooth(76,138,y)
        z=z+ang+(8.45*smooth(28.,6.,z)+3.48)*np.exp(-((y-3.5)/24.)**2)
        return skin(t,w*u,y,z)
    def base(n,prof,k,ink=.37):
        z,w,d,val=np.array(prof).T[:,:,None]
        p=sole(a[None,:],z,w,d)
        grid('Boot • '+n,p,k,1,val,ink,caps=True,hint=True)
    base('storm sole',[(5,50,92,.64),(5.3,53,98,.8),(6.2,54.5,99,1),(14,55,99,1),(18.,53,97,.88),(19.,49,95,.74)],'tread',.64)
    base('rolled edge',[(16.,50,94,.81),(17,54,99,.88),(21.,55.,99.5,1.07),(30,55,99.5,.95),(33.,54,99,.95),(33.8,50,96,.88)],'piping')
    base('thread channel',[(23.1,54,99.8,.84),(24.4,55.3,100,1.),(27,55.7,100.35,1),(29,54.,99.2,.94)],'earth',.15)
    base('upper welt',[(31.7,51,97,.82),(32.1,54.5,99.2,.99),(34.,54.5,99.6,1.1),(36.,54.,99,1),(37.,49,96,.93)],'earth',.25)
    stitch('Boot • welt teeth',sole(a,26.,55.46,100.47),'lace',step=5.9,ratio=.62,r=.72,loop=True,face=(0,0,1))
    for f,d,w in [(-44,13,32),(-22,10,38),(29,10,46),(50,10,49),(70,10,48),(91,10,46),(111,10,40),(127,9.5,27)]:
        z=5.91+4.8*smooth(86,136,f)
        basis=np.array([[c,-s,0],[s,c,0],[0,0,1]])
        tablet('Sole • toothed tread',place([0,f,z]),basis,(w,d,6.17),4,'tread',ink=.16)
    for d in (-1,1):
        for i,t in enumerate([.29,.58,.87,1.19,1.43,1.59,1.75,1.93,2.39,2.75,3.0]):
            t*=d
            if d*t>1.7 and d*t<2.08:continue
            loc=sole(t,6.,52,97)
            f=norm(sole(t+.04,6,53,99)-sole(t-.04,6,53,99))
            side=np.cross([0,0,1],f)
            tablet('Sole • outer lug',loc,(f,side,[0,0,1]),(8.,4.1,6.),1.88,'tread',ink=.14)
    # Upper: the same continuous profile drives all fitted leather panels.
    seq=np.array([(33,48,94,40),(37,51,97,40),(44,51,96,40),(55,50.7,94.9,39),
      (66,49.8,90,35),(76,48,82,27),(81,46,75,20),(85,44.2,69,14),
      (92,43.2,60,5),(104,42.9,53.9,-1),(115,43,51,-2),(127,44,50,-3),(143,46,51,-4),
      (155,46,52,-4),(177,39.4,44,-5)])
    def upper(t,v,delta=0.):
        t,v=np.broadcast_arrays(t,v)
        h,w,d,cy=np.moveaxis(fit(seq,v),-1,0)
        r=smooth(5.5,11,v)*smooth(13,11.,v)
        wrinkle=1.66*np.sin(v*3.46+np.sin(t)*1.91)*r
        u=ss(t,.803);f=cc(t,.808)
        x=(w+delta+wrinkle)*u
        y=cy+(d+delta+wrinkle)*f
        z=h+delta*smooth(8,5,v)*smooth(3,6,v)*smooth(-.4,.71,f)
        return skin(t,x,y,z)
    uv=np.meshgrid(a,np.r_[0,1,2,3,4,5,6,7,8,8.52,9,9.5,10,10.5,11,11.5,12,13,14])
    pp=upper(*uv)
    grid('Boot • oiled upper',pp,'foot',1,(.942+.058*np.sin(uv[1]*3.46+1.91*np.sin(uv[0]))*smooth(6.,10.,uv[1])),.53,caps=True,hint=True)
    def patch(n,u,limit,material,delta):
        v=np.array([0,.07,.23,.39,.62,.77,.92,.975,1.0])[:,None]
        end=limit(u)
        t=np.broadcast_to(u,(len(v),len(u)))
        z=1.03*(1.-v)+v*end
        p=upper(t,z,delta)
        grid(n,p,material,1,.945+.075*np.sin(pi*v),.41,False,hint=p-place([0,20,55]),th=delta+.61,bevel=.51)
        cord(n+' • raised lip',upper(u,end,delta+.41),.84,'oil',face=(0,0,1),s=1)
        stitch(n+' • thread',upper(u,end-.36,delta+.5),'felt',step=4.4,r=.39,s=1,face=(0,0,1))
    front=np.linspace(-1.592,1.592,41)
    patch('Boot • toe guard',front,lambda a:5.96+.85*np.cos(a)-2.11*smooth(.84,1.55,abs(a)),'cap',1.94)
    patch('Boot • rubber toe',np.linspace(-.77,.77,21),lambda a:4.91-1.89*smooth(.06,.806,abs(a)),'foot',3.32)
    patch('Boot • counter',np.linspace(1.928,2*pi-1.928,33),lambda a:3.79+2.69*cc(a-pi,.82),'cap',1.92)
    # Quarter seams, two small studs each side.
    for j in (-1.,1.):
        for t,v in [(.78,3.1),(.922,4.78),(1.285,3.7)]:
            n=norm([j*sin(t)*c+s*.57,cos(t)*c-s*j*sin(t),.18])
            button('Boot • rivet',upper(j*t,v,1.97),n,2.74,'copper',1.28,ink=.19,k=10)
        path=np.array([[.64,9.71],[.76,8.29],[1.08,7.8],[1.41,7.7],[1.67,6.5],[1.852,5.4],[2.,4.0]])
        line=upper(j*path[:,0],path[:,1],.66)
        cord('Boot • quarter seam',line,.83,'felt',face=(0,0,1))
        path=np.array([[2.265,5.5],[2.223,7.4],[2.18,9.],[2.25,10.62],[2.28,12.8]])
        cord('Boot • quarter seam',upper(j*path[:,0],path[:,1],.28),.79,'tea dark',face=(1,0,0))
    # Boot top folded over the shaft with a warm highlight along the roll.
    def cuff(a,z,w,d):
        arc=np.exp(-(np.abs(np.sin(a))/.48)**2.77)*smooth(.38,.83,np.cos(a))
        x=w*ss(a,.885)
        y=d*cc(a,.93)-3
        z=z+arc*(3.3+11.8*smooth(181,140,z))+np.sin(a*4)*1.69+2.9*b*np.sin(a)+np.cos(3*a+.6)*2.3
        return place(cols(x,y,z))
    z,w,d,sh=np.array([(138,44,49,.64),(138,50,55,.79),(141,51,56,.85),(146,54,57,.94),
        (153,54,58,1),(173,56.2,59,1),(183,55,58,1.02),(188,52,55,1.01),(190,44,49,.97),(189,38,42,.85),
        (185,33.6,38,.64),(177,31.,35,.51),(173,34,38,.47),(166,42,45,.62),(146,43,47,.66)]).T[:,:,None]
    grid('Boot • rolled collar',cuff(a[None,:],z,w,d),'cuff',1,sh,.48,loop=True,hint=True)
    cord('Boot • rolled seam',cuff(a,143.3,52.66,56.9),.94,'felt',face=(0,0,1),s=1,loop=True)
    stitch('Boot • rolled stitch',cuff(a,147.45,53.8,57.52),'buckskin',r=.41,loop=True,face=(0,0,1))
    # Drape the lace patch directly on the vamp.
    def tongue(u,t,h=0):
        return upper(u*(.787-.037*(t-8)),t+.11*np.cos(u*2),h)
    def patch2(U,V,c,pad):
        end=V[None,:]
        x,v=np.meshgrid(U,V)
        x*=1-.16*(np.abs(v-9.16)/1.39)**5
        p=tongue(x,v,pad)
        grid('Boot • saddle',p,c,1,1.,.36,False,hint=[0,1,.39],th=2.53,bevel=.54)
    patch2(np.linspace(-.974,.974,15),np.linspace(7.87,10.55,10),'felt',3.)
    patch2(np.linspace(-.918,.918,15),np.linspace(8.06,10.42,10),'oxblood',4.33)
    for j in [-1,1]:
        conn=[]
        for k in [-1,1]:
            u=.34*j*k;v=9.24+.775*k
            p=tongue(u,v,5.14);q=norm([u*.87,1.,.53])
            button('Boot • brass eyelet',p,q,3.71,'aged',1.26)
            button('Boot • eye',p+q*1.09,q,2.8,'oil',1.15)
            conn.append(p+q*1.45)
        path=np.array([conn[0],tongue(-.16*j,8.855,7.69),tongue(0.,9.22,9.1+1.94*j),
                             tongue(.16*j,9.595,7.68),conn[1]])
        cord('Boot • crossed laces',path,1.97,'lace',s=2,k=8,sub=1)
