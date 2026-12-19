"""Spring formations, seepage ledges and the broken fan of falling water.
The origin is on the waterline. Leave x ∈ [-1.25,1.25], z < 1.6 open."""
from Calyx import *
from Climber import fountain,tendril,thicket

def apron(s,p,heading,width,depth,height,seed,wet=False):
    # Mineral water lay down a set of nested rims around a tongue of
    # travertine. They sag in the hollows but stay connected by a skirt.
    n=s.n(35 if wet else 21,14 if wet else 10)
    a=TAU*np.arange(n)[None,:]/n
    row=np.array([[-1.,.716,.146],[-.721,.814,.214],[-.33,.907,.316],
            [-.12,.993,.468],[-.059,.998,.534],[.041,.934,.231],
            [.177,.961,.473],[.27,1.015,.516],[.327,1.021,.812],
            [.361,.981,.875],[.402,.946,.716],[.413,.817,.439],
            [.406,.731,.328],[.457,.671,.517],[.53,.624,.681],
            [.54,.54,.781],[.553,.391,.717],[.572,.182,.447],[.579,.05,.341],[.553,.004,.216]])
    if s.far:row=row[[0,3,5,8,10,13,15,19]]
    elif not wet:row=row[[0,1,3,4,5,7,8,10,12,13,15,17,19]]
    h=row[:,0,None];k=row[:,1,None];l=row[:,2,None]
    grooves=np.cos(6.217*a+.111*seed)+.541*np.sin(13.*a+seed)
    tongue=.934+.126*np.cos(3.*a+.863*seed-.133*h)+.081*grooves
    tongue+=.027*np.sin(9.*a+.8*seed)+.021*np.cos(5.*a+11.*h+seed)
    fall=.149*np.sin(a*3.+seed)+.033*grooves
    flutes=soft(-.27,.836,np.sin(9.*a+seed)+.247*np.sin(15.*a-.3*seed))*.6
    H=h+k*(fall-(1.-soft(-.068,.384,h))*flutes)
    gx=k*tongue*signed(np.sin(a),.813);gz=k*tongue*signed(np.cos(a),.88)
    B=p+point(width*gx,height*(H+.146*gx),depth*gz)@rot_y(heading).T
    t=.11+.719*l+.037*grooves+.065*np.cos(4.*a+seed)-.264*flutes*soft(.291,-.67,h)
    c=hue('493f32','d4bea0',t)
    c=hue(c,'b9ceba',.313*soft(.377,.669,t))
    c=hue(c,'476459',soft(.28,.611,np.sin(a*3.+seed))*.336)
    s.mesh('Dripstone laminae',B,c,ROCK,loop=True,weight=-4.9,st=curve_uv(a/TAU,l))

def rim(s,path):
    # The real front gap remains walkable. Scatter beds in pockets to make
    # the shoulders different, rather than placing a row around the pool.
    for j,(a,t,size) in enumerate([(1.217,1.01,.491),(1.763,1.034,.787),(2.133,1.004,.382),
                   (2.343,1.012,.566),(2.367,1.112,.32),(-2.287,1.057,.424),
                   (-2.176,1.022,.745),(-1.772,1.024,.441),(-1.61,1.063,.697),(-1.31,1.011,.423)]):
        p=path(a,t,.119)
        apron(s,p,a,size*1.41,size+.11,size*.561,1.88*j)
        if s.far:continue
        for k in range(3):
            offset=side(a)*size*.819*cos(k*3.24+j)
            q=p+offset+arm(a)*size*(.121-.486*sin(k*3.136+j*2.1))+.014*UP
            m=size*(.484+.124*cos(k*2.041+1.6*j))
            apron(s,q,a,m,m*1.141,m*.43,2.61*j+3.517*k)
    for i,(x,z,r) in enumerate([(-2.837,-2.041,.59),(-2.671,-2.663,.338),
            (-3.062,-.741,.797),(3.061,-1.727,.373),(3.354,-1.22,.743),
            (2.86,-.419,.519),(2.917,.803,.541),(-2.166,1.541,.236),(2.091,1.723,.281)]):
        p=v(x,.082,z)
        apron(s,p,.718*i,r*1.169,r*1.316,.18+.171*r,i+.121,True)
        if i%3==2:
            q=p+v(.066,.176,-.113)
            apron(s,q,.83*i,r*.837,r*.991,.147+.114*r,.449+i)
            fountain(s,q+.046*UP,pi+.627*cos(i),i,.52*r,6)

def wall(s):
    from Headwall import outcrop
    # Asymmetric mineral lips where the fissure breaks through. The dry
    # shelves stand clear of the stream, with a darker wet face beneath.
    p=v(.434,0.,3.673)
    outcrop(s,p+v(.021,1.074,.076),(1.311,1.417,.813),2.,tilt=.086,small=True)
    outcrop(s,p+v(.098,2.417,.736),(1.682,.83,.799),2.3,tilt=-.091,small=True)
    for i,(x,z,height,r,lean) in enumerate([(-1.076,3.421,2.62,.614,-.021),
                (-.712,2.76,1.574,.457,.117),(-1.529,2.49,.916,.667,.073),
                (1.847,3.192,2.131,.617,.026),(1.612,2.693,1.136,.617,.143),
                (1.486,2.406,.537,.387,-.147)]):
        origin=v(x,.424*height,z)
        M=outcrop(s,origin,(r,.628*height,r*.887),2.63*i+5.017,tilt=lean,small=True)
        apex=M[-2].mean(axis=0)
        if i in (0,1,3):
            apron(s,apex+.074*FRONT-.204*UP,lean,r*1.371,r*1.17,.367,1.74*i,True)
            if i!=1:apron(s,apex-.151*RIGHT-.212*BACK-.026*UP,lean,r*1.127,r*1.387,.31,4.72+i)
        if i in (1,2,4,5):
            row=M[-2 if s.far else -4]
            fountain(s,row[np.argmin(row[:,2])]-.011*UP,3.17,.271+i,.549 if i!=5 else .447,9)

        if i in (0,3):
            tendril(s,apex+.334*FRONT-.167*UP,1.02+.16*i,pi,.912+i,.81)
    # The source hides under a thick brow rather than starting on the skyline.
    outcrop(s,v(.263,3.013,4.512),(1.637,.823,.861),7.811,tilt=-.219,small=True)
    for side0 in (-1,1):
        q=v(.436+side0*.874,2.669,3.514)
        outcrop(s,q,(.366,.419,.597),3.77+side0,tilt=.03,small=True)
        fountain(s,q+.299*UP+.116*FRONT,pi,.613+side0,.517,7)
        for j in range(3):
            step=v(.46+side0*(.41+.187*j),2.79+.13*cos(2.483*j),3.858-.144*j)
            tendril(s,step+.136*UP,.264+.116*sin(j+1.568*side0),3.31+j*.57,.82*j+side0,.707)
    for a,(x,z,w) in enumerate([(-2.06,2.709,.384),(-1.224,2.361,.633),
            (-.671,2.271,.299),(1.421,2.548,.37),(1.979,2.67,.457)]):
        apron(s,v(x,.151,z),a*2.74,w,w*.886,w*.671,.73*a)

def canopy(s):
    # Use branches down to the last leafy spray. Allow small holes and dark
    # gaps back to the cliff. Both meshes use the same eight branch sockets.
    s.group='88b Shade boughs'
    nodes=[((-3.45,4.216,.25),(-2.31,4.953,-1.729),.138,1.09),
           ((-2.981,4.696,-.65),(-3.784,4.811,-2.028),.132,.94),
           ((-2.841,4.82,-.93),(-1.337,4.637,-.357),.113,1.02),
           ((-4.363,2.967,1.452),(-3.771,3.784,.117),.108,1.016),
           ((-2.793,3.916,2.329),(-3.597,4.623,2.88),.119,.862),
           ((-1.414,4.456,3.272),(-1.683,4.519,1.815),.103,1.07),
           ((-.786,4.33,3.322),(.397,4.081,2.993),.109,.793),
           ((1.121,4.561,3.683),(2.281,4.597,2.883),.117,1.12)]
    for j,(a,b,r,scale) in enumerate(nodes):
        thicket(s,v(*a),v(*b),r,j*2.376,scale)
    for j,(o,h,turn) in enumerate([((-2.791,4.808,-1.066),1.772,2.23),((-1.414,4.391,3.296),1.573,3.67),
          ((-.81,4.354,3.336),1.316,3.13),((-2.976,3.876,2.217),1.833,2.116),((1.234,4.481,3.841),1.121,3.05)]):
        p=v(*o)
        tendril(s,p,h,turn,j*1.79,1.141)
        tendril(s,p+arm(turn)*.129,h*.643,turn+.83,j*2.39,.771)

def spill(s):
    """A shallow flecked lip, three tongues, then a spreading curtain.
    Water falls under gravity. Keep the seams in the pockets of the rock."""
    s.group='87b Split outflow'
    o=v(.434,0.,3.673)
    def path(u,t,j):
        # t measures time along a ballistic fall past the overhang.
        distance=soft(-.13,.36,t)
        drop=(np.maximum(0.,t-.19)/.81)**1.843
        k=.061+.032*np.cos(7.39*u+1.141*j-t*3.1)
        y=2.684-.051*u+.027*np.sin(9.7*u+.33)+.022*np.cos(18.*u+1.7)-2.861*drop
        y+=.014*np.sin(u*27.1+4.641*t)+.039*np.sin(u*13.68+t*9.)-.046*t
        x=u*(.711+.178*distance+.153*t*t)+.056*t+.039*np.sin(7.6*t+5.813*u)*t
        z=.436-1.264*(1.-np.exp(-6.73*t))-.639*t+u*.121-.08*u*u
        z+=k*np.cos(u*14.97+2.717*t)+.033*np.sin(u*37.116-t*4.781)
        if j==0:z-=.061+.071*t
        if j==2:
            z+=.134
            y-=.134+t*.048
        return o+point(x,y,z)
    # Fine rivulets, islands of exposed rock, occasional silver splinters.
    for j,(lo,hi,n,origin) in enumerate([(-.577,.324,27,.0),(.353,.819,18,.0),(-.934,-.739,12,.073)]):
        def section(x,t):
            u=lo+(hi-lo)*x
            u=u+.046*np.sin(8*t+.764*j)+.087*t*np.cos(u*3.1+1.271*t)
            pinch=soft(.073,.43,t)*(.123+.071*np.sin(2.49*t+1.38*j))-.194*soft(.621,.962,t)
            u+=pinch*(.513-x)
            return u,path(u,t,j)
        t=np.linspace(origin,1.,s.n(31,14))[:,None]
        x=np.linspace(0.,1.,s.n(n,max(6,n//2)))[None]
        u,P=section(x,t)
        brush=.172+.213*t+.189*np.sin(16.12*u+1.641*t)+.148*np.cos(42.06*u-4.6*t)
        brush+=.207*np.sin(33.14*u-2.391*t)+.121*np.cos(60.23*u+4.74*t)
        c=hue('235750','bfebe1',brush)
        c=hue(c,'e1efe4',.397*soft(.39,.493,abs(x-.5)))
        s.mesh('Silken stream',P,c,FALL,st=curve_uv(u,t*2.78),weight=.64)
        for k in range(12 if j==0 else 6):
            if s.far and k%3:continue
            seed=k*2.379+j*.371
            u0=.5+.477*sin(seed)
            start=origin+.42+.381*cos(seed*2.37)
            end=min(.978,start+.337+.213*cos(seed)**2)
            t=np.linspace(start,end,s.n(16,7))[:,None]
            width=(.031+.027*sin(seed))*(.127+np.sin((t-start)*pi/(end-start)))
            x=u0+width*np.array([-1.,0.,1.])[None]+.046*np.cos(t*7.76+seed)
            u,R=section(x,t)
            arc=np.sin(pi*(t-start)/(end-start))
            R+=point(-.013*arc,.004*arc,arc*(-.018-.019*sin(seed)**2)+.005)
            C=hue('497865','e0ece4',.18+.646*arc+.157*np.cos(19.*t+seed))
            s.mesh('Current thread',R,C,FALL,st=curve_uv(u,t*2.78),weight=.69)
    # Spray rolls forward onto the pool, trailing thin interrupted arcs.
    for j in range(12):
        if s.far and j%2:continue
        u=-.861+.137*j
        p=path(u,.967,0 if u<.253 else 1)
        p[1]=.086
        r=.137+.081*cos(j*1.757)**2
        q=p+FRONT*.042
        s.orb('Churn',q,(r*.861,r*.364,r*.833),'92c3b6',FALL,s.n(8,5),s.n(5,3),power=.917,ruffle=.26)
        if s.far:continue
        for k in range(2):
            t=np.linspace(0.,1.,9)
            phase=j+1.371*k
            h=r*(.377+.398*sin(phase*1.739)**2)
            foam=p+point((t-.22)*r*(.71+cos(phase)),.007+h*np.sin(pi*t),-.183*t-.091*np.sin(3.*t+.031*phase))
            s.stroke('Breaking lace',foam,.002+r*.037*np.sin(pi*t),'9dcfbe',FALL,4,1,axis=BACK)
