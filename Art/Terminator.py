"""One sided facial lighting curves, in the same mm stations as Visage.
SDF channels encode signed *distances*, the raw data is not a color texture."""
import ast
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from scipy.interpolate import PchipInterpolator
src=Path(__file__).parent
N=512
x,y=np.meshgrid((np.arange(N)+.5)*256/N-128,(np.arange(N)+.5)*256/N+320)
def distance(mask):
    # Union is positive in direct light. 1/2 pixel moves the boundary to the edge.
    a=distance_transform_edt(mask)-distance_transform_edt(~mask)
    return (a-.5*np.sign(a))*256/N
def channel(p):return np.clip(np.rint(p*255),0,255).astype(np.uint8)
def arc(offsets):
    anchors=[320,365,389,407,420,436,446,455,459,462,465,469,476,488,497,503,513,522,528,540,576]
    curve=PchipInterpolator(anchors,offsets)(y)
    return .5+distance(x>curve)/224.
def veil():
    # Project each authored lock to the face plane. Include taper and a short penumbra.
    tree=ast.parse((src/'Ivory.py').read_text(encoding='utf-8'))
    f=next(i for i in tree.body if getattr(i,'name','')=='fringe')
    fringe=ast.literal_eval(f.body[0].value)
    shape=y<376.
    for root,tip,last,width,bow,depth in fringe:
        lay=np.clip((last-y)/26.,0,1)
        spine=tip+(root-tip)*lay*.43+bow*np.sqrt(lay)
        thickness=width*(.06+1.04*lay**.57)
        shape|=(abs(x-spine)<thickness)&(y<last)
    return .5+gaussian_filter(distance(shape),1.65)/42.
def soft():
    nose=np.exp(-((x/3.42)**2+((y-462.)/2.14)**2))
    lip=np.exp(-((x/16.4)**2+((y-518.)/2.)**2))
    peach=np.exp(-(((np.abs(x)-72.)/23.5)**2+((y-465.)/12.7)**2))
    return .67*nose+.386*lip+.58*peach
if __name__=='__main__':
    # Near temple, bridge and lower cheek have deliberately different turning angles.
    front=arc([-77,-74,-73,-69,-65,-59,-66,-62,-58,-57,-60,-64,-63,-61,-57,-54,-50,-40,-26,-17,-17])
    profile=arc([-11,-14,-9,-5,-3,-6,-6,-6,-9,-11,-8,-4,-4,-3,-3,-1,-2,-1,3,4,4])
    data=np.stack((front,profile,veil(),soft()),-1)
    dest=src.parent/'Assets/Moss/Models/Prism.tint'
    channel(data).tofile(dest)
    print('Prism',dest,N,'mm signed range',112,'mm fringe range',21)
