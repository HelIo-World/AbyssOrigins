"""Fourth-layer forepaws. One skin from the chest opening to the nail bed.
The UV spine runs shoulder 0, elbow .46, low wrist .70, fingertips 1.
Working axes in mm: screen-right, down, towards the camera.
"""
from Form import *

FRONT='05 • Torso'

# Keep the shoulder short and soft. There is no wrist band. Section 0 is
# on the chest opening, the changes of radius above and below the elbow are
# deliberately gradual. The last five sections turn back under the pads.
# Center xyz, radial half-width and half-depth, roll, distance about elbow.
profile=[
    (38,559, 7, 5, 6, .00, -187),
    (45,560,12,19,21, .00, -177),
    (57,566,19,29,30, .02, -160),
    (70,582,25,31,32, .06, -140),
    (82,605,34,31.8,31, .13, -116),
    (93,631,43,31.3,30.9, .20, -85),
    (101,659,52,30.5,30.2, .29, -55),
    (108,684,59,30.3,30.9, .37, -26),
    (115,708,67,31.1,31.6, .43, 0),
    (123,731,76,33.3,32.7, .48, 26),
    (132,755,87.6,36.9,34.1, .52, 54),
    (143,780,100,42.1,37.5, .54, 84),
    (154,806,112,47.2,40.5, .54, 115),
    (162,826,121.6,48.2,40.1, .54, 138),
    (167.5,840,128.2,43.7,36.1, .54, 154),
    (171,849,132.4,34.8,28.1, .54, 165),
    (173.2,854.6,135.1,23.3,19., .54, 172),
    (174.5,857.9,136.7,11.8,9.9, .54, 176),
    (175,859.1,137.3,.055,.052, .54, 177.4)
]

def make(chest):
    # Parallel transport avoids the twisting seam of fixed-axis ellipses.
    rows=spline(profile,4)
    t=rows[:,6]
    mid=rows[:,:3]
    # Set the forearm slightly forward of the folded sash and satchel flaps.
    mid[:,2]+=12.*soft(-108.,132.,t)
    mid[:,0]+=3.6*soft(-119.,97.,t)
    tangent=norm(np.gradient(mid,axis=0))
    u,v=axes(tangent,[0.,0.,1.])
    roll=rows[:,5:6]-.477*soft(-146.,113.,t[:,None])
    sa=np.sin(roll);ca=np.cos(roll)
    U=u[:,0]*ca+v[:,0]*sa
    V=v[:,0]*ca-u[:,0]*sa
    a=np.arange(36)[None,:]*(2*pi/36)
    uvlen=np.where(t<0,.46*(1+t/187),.46+.54*t/177.4)
    uv=np.stack(np.broadcast_arrays(a/(2*pi),uvlen[:,None]),-1)
    # A very slight dorsal crown. Paw fur shares the shoulder's palette.
    pad=soft(74,145,t[:,None])
    m=rows[:,3:4]*np.sin(a)
    n=rows[:,4:5]*np.cos(a)*(1.+pad*(.026*np.cos(3*a)-.044*np.cos(a)))
    points=mid[:,None]+U[:,None]*m[...,None]+V[:,None]*n[...,None]
    import Shoulder
    borders=Shoulder.bridge(chest,points)
    shade=1.-.019*np.maximum(0.,np.cos(a))*pad-.024*soft(129.,177.,t[:,None])
    dye=mix(color('e0c9aa',shade),color('e2cdae',shade),pad[...,None])
    ink=(.07+.56*soft(-151,-87,t)+.127*soft(42,126,t))[:,None]+0*a
    dye[:13]=mix(chest['c'][borders[0]][None,:],dye[:13],soft(0,12,np.arange(13))[:,None,None])
    mesh=grid('Soft arm',points,dye,2,ink.reshape(-1),FRONT,loop=True,uv=uv)
    Shoulder.fuse(chest,mesh,borders)
    mirror(mesh)
    # Four small keratin tips, subtly hooked back towards the inner pad.
    # Roots enter the fur dome at independent depths. Different lengths keep
    # their arc readable at walking distance, without a separate glove edge.
    axis=norm(mid[-1]-mid[4*11])
    # The tips leave the rounded edge across its tangent, with no side pins.
    width=norm(np.cross(axis,V[-3]));palm=norm(np.cross(width,axis))
    tip=mid[-1]
    for j,(span,start,end,radius) in enumerate([
        (-25.6,-21.,6.2,5.87),(-8.8,-14.5,15.4,6.42),(8.,-14.,14.7,6.29),(24.8,-20.,6.2,5.87)]):
        root=tip+span*width+start*axis+1.2*palm
        along=norm(axis+.0048*span*width)
        knots=[]
        for g,w,c in [(0,.4,0.),(.26,.91,.47),(.48,1.,1.13),(.7,.868,2.39),(.89,.56,4.68),(.981,.247,6.21),(1.,.022,6.7)]:
            pt=root+g*(end-start)*along+c*palm
            knots.append((*pt,radius*w,radius*w*1.09))
        def silver(c,p,a,t):
            return color(c,.823+.182*soft(.2,.72,t)+.076*np.cos(a-.56))
        mirror(sweep('Pearl claw '+str(j+1),knots,'a5a3a1',13,.465,FRONT,seg=14,k=3,guide=palm,paint=silver))
    # Short opposing claw sits just inside the rim. In the greeting this
    # one turns behind the broad back of the paw, leaving four nails on top.
    base=tip-34.*axis+33.5*width+1.5*palm
    keys=[]
    for d,w in [(0,.31),(.30,.94),(.52,1.),(.76,.797),(.95,.38),(1.,.02)]:
        bead=base+(22.7*d-4.84*d*d)*width+(17.2*d+1.82*d*d)*axis+(5.8*d+2.1*d*d)*palm
        keys.append((*bead,5.8*w,5.98*w))
    mirror(sweep('Pearl claw 5',keys,'aaa8a3',13,.44,FRONT,seg=12,k=3,guide=palm,paint=silver))
    # The single oval pad shown on an open paw is on the *inside*. The
    # backside visible in the clasped illustration remains plain soft fur.
    i=4*13
    a=np.arange(26)[None,:]*(2*pi/26)
    b=np.linspace(-pi/2+.002,pi/2-.002,13)[:,None]
    pp=mid[i]+V[i]*34.6-U[i]*3.6
    pp=pp+V[i]*(5.31*np.cos(a)*np.cos(b))[...,None]+U[i]*(13.9*np.sin(a)*np.cos(b))[...,None]+tangent[i]*(15.3*np.sin(b))[...,None]
    mirror(grid('Palm pad',pp,'bdb8ac',2,.405,FRONT,loop=True))

