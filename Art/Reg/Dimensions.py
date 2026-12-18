"""Bind landmarks of the drawing and contact landmarks of the soles."""
from Bench import *
HIP=np.array([80.,790.,-1.])
KNEE=np.array([94.,1025.,8.])
ANKLE=np.array([99.,1261.,-4.])
TOE=np.array([99.,1331.,60.])
ARM=np.array([104.,489.,-1.])
ELBOW=np.array([174.,636.,-14.])
PALM=np.array([244.,837.,32.])
TRAIL=np.array([[93.,445.,112.],[129.,623.,150.],[146.,855.,193.],[151.,1055.,209.]])
SHORT=np.array([[112.,458.,-16.],[151.,565.,-81.],[201.,774.,-148.],[213.,963.,-201.],[203.,1053.,-217.]])
def bones():
    from Measure import joint,landmarks
    ret=[]
    def add(name,parent,fromP,toP):
        g=joint(name)
        ret.append(dict(label=name,parent=parent,at=world(landmarks(fromP,g)),end=world(landmarks(toP,g))))
    add('Basin',-1,[0,776.,-1.],[0.,658.,-5.])
    add('Spine',0,[0,658.,-5.],[0.,538.,-4.])
    add('Chest',1,[0.,538.,-4.],[0.,439.,-4.])
    add('Neck',2,[0.,439.,-4.],[0.,368.,0.])
    add('Head',3,[0.,368.,0.],[0.,151.,0.])
    for s,leaf in ((-1,'.R'),(1,'.L')):
        k=[s,1,1];i=len(ret)
        add('Hip'+leaf,0,HIP*k,KNEE*k)
        add('Knee'+leaf,i,KNEE*k,ANKLE*k)
        add('Ankle'+leaf,i+1,ANKLE*k,TOE*k)
        add('Toe'+leaf,i+2,TOE*k,[99.*s,1334.,118.])
    for s,leaf in ((-1,'.R'),(1,'.L')):
        k=[s,1,1];i=len(ret)
        add('Arm'+leaf,2,ARM*k,ELBOW*k)
        add('Forearm'+leaf,i,ELBOW*k,PALM*k)
        add('Hand'+leaf,i+1,PALM*k,[242.18*s,905.66,39.75])
        add('Knuckles'+leaf,i+2,[242.18*s,905.66,39.75],[238.62*s,927.59,42.9])
        add('Fingertips'+leaf,i+3,[238.62*s,927.59,42.9],[229.44*s,962.51,48.71])
        add('Thumb'+leaf,i+2,[243.52*s,861.85,75.59],[219.56*s,900.2,102.33])
    for s,leaf in ((-1,'.R'),(1,'.L')):
        k=[s,1,1];i=len(ret)
        add('Braid'+leaf,2,TRAIL[0]*k,TRAIL[1]*k)
        add('BraidMiddle'+leaf,i,TRAIL[1]*k,TRAIL[2]*k)
        add('BraidTip'+leaf,i+1,TRAIL[2]*k,TRAIL[3]*k)
    add('Cape',2,[0.,452.,-133.],[0.,731.,-186.])
    add('CapeTrain',31,[0.,731.,-186.],[0.,1084.,-212.])
    for s,leaf in ((-1,'.R'),(1,'.L')):
        k=[s,1,1];i=len(ret)
        add('Mantle'+leaf,2,SHORT[0]*k,SHORT[1]*k)
        add('Wing'+leaf,i,SHORT[1]*k,SHORT[2]*k)
        add('WingLower'+leaf,i+1,SHORT[2]*k,SHORT[3]*k)
        add('WingTip'+leaf,i+2,SHORT[3]*k,SHORT[4]*k)
    assert len(ret)==41
    return ret
def sideweights(o,names,y,slices):
    # Cross-fade neighbouring sections only; largest four ties are quantised at export.
    ws={};prev=1.
    for label,(lo,hi) in zip(names,slices):
        u=soft(lo,hi,y);ws[label]=prev-u;prev=u
    ws[names[-1]]=prev;o['weights']=ws
    return o
def trunk(o):
    y=o['p'][:,1]
    return sideweights(o,['Head','Neck','Chest','Spine','Basin'],y,[(360.,398.),(401.,463.),(532.,599.),(623.,718.)])
