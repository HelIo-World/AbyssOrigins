"""Read index locations on the original meshes, never resample or save them."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Catalog import *
inspect={
    'Sleeve • upper.001':([0,2,4,6,8,10,12,14,16,18,20,22,24,25,26,28,30,32,35],range(0,28,2)),
    'Shoulder stripe.001':([0,1,5,10,20],range(5)),
    'Elbow skin.001':([4,7,9,11,13,15,18,20],range(0,24,3)),
    'Safari coat':([3,4,6,7,8,10,12,15,17,20,22,24,26],range(11,42,4)),
    'Standing collar':([0,2,3,4,5,7,9],range(0,31,3)),
    'Turned lapel.001':([0,3,6,9,12,13,14,15,16,18,19,21,24],range(0,10,2)),
    'Rolled palm.001':([0,3,5,8,10,13,15],range(0,25,4)),
    'Gloved finger 0.001':([0,2,5,7,8,10,11,13,15],range(0,13,2)),
}
with (proof/'Indices.txt').open('w',encoding='utf-8') as f:
    for name,(rows,columns) in inspect.items():
        o=bpy.data.objects[name];dims=o['knots']
        points=summary(o).reshape(*dims[:2],3)
        f.write(name+' '+str(list(dims))+'\n')
        for row in rows:
            f.write(' %2d: '%row+'  '.join(str(j)+'('+','.join('%.0f'%v for v in points[row,j])+')' for j in columns)+'\n')
