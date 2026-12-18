"""Pose inspection of exported bones with the same four packed weights as Unity.
Tests/Reg/Track.ps1 records the pure RegMotion solver into .track files first.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Bench import *
from Export import read_source,reduce_lod
from InspectReg import arg
import InspectReg as Inspect
class Frame:
    def __init__(self,i,record):
        self.id=i
        self.blink,self.smile,self.eyeX,self.eyeY,self.cycle,self.time=record[:6]
        self.foot=record[6:12].reshape(2,3)
        self.bones=record[12:].reshape(-1,3,4)
    def matrix(self,piece):
        b=piece['binding']
        return (self.bones[b['j']]*(b['w'][:,:,None,None].astype('f')/255.)).sum(1)
    def posed(self,piece):
        b=piece['binding']
        target=b['target']
        v=world(piece['p'])
        mat=self.matrix(piece)
        d=target[:,:3].astype('f')*np.where(target[:,3:4]==1.,self.blink,self.smile)
        return np.einsum('ijk,ik->ij',mat[:,:,:3],v+d)+mat[:,:,3]
def frames(name):
    records=np.fromfile(PROOF/(name+'.track'),'<f4').reshape(-1,41*12+12)
    return [Frame(i,r) for i,r in enumerate(records)]
def poseSet(name,picks):
    a=frames(name)
    ids=[int(i) for i in picks.split(',')]
    return [a[i] for i in ids]
def gallery(name,output,picks,mode):
    poses=poseSet(name,picks)
    first=poses[0]
    axis=[float(n) for n in arg('--angles','').split(',') if n]
    camera=Inspect.angles
    if mode in ('sweep','line','torso','wrist'):
        n=len(poses)
        if not axis:axis=[0.,-42.,90.] if mode=='line' else ([0.] if mode=='wrist' else [0.,-37.,-75.])
        cols=int(arg('--cols',3 if n%3==0 else 4))
        dims={'sweep':(807,1500,682,0.),'line':(879,1500,689,0.),'torso':(886,788,647,0.),'wrist':(356,444,412,135)}[mode]
        Inspect.angles=lambda tag: ([(axis[i%len(axis)],float(arg('--pitch','1.'))) for i in range(n)],cols,*dims)
    else:
        if len(poses)==1:poses*=len(camera(mode)[0])
    print(name,picks,'phase',tuple(round(float(f.cycle),3) for f in poses),flush=True)
    Inspect.main(mode,output,poses)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Inspect.angles=camera
def prepare():
    read_source()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lod=int(arg('--lod','0'))
    if lod:
        reduced=reduce_lod(data,lod-1)
        for o in reduced:
            for channel,kind in (('shut',1),('smile',2)):
                if channel in o:o[channel]=o['binding']['target'][:,:3].astype('f')*[1000.,-1000.,-1000.]
        data[:]=reduced
if __name__=='__main__':
    prepare()
    for shot in arg('--series','still:idle:first:hero').split(';'):
        name,out,ids,mode=shot.split(':')
        gallery(name,out,'27' if ids=='first' else ids,mode)
