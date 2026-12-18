"""Render the MSH1 files themselves using identical cameras for both levels.
Files are reloaded in Blender without touching the scene or prefab database."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
project=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(project/'Art'/'Goblet'))
from Workshop import *
import argparse,re,struct
names=re.findall(r'"([A-Za-z]+)"',(DEST.parent/'Editor'/'GobletBuild.cs').read_text('utf-8-sig').split('string[] Names =')[1].split('};')[0])

def unpack(model):
    data.clear()
    with (DEST/(model+'.meshbin')).open('rb') as f:
        label,n,m,width=struct.unpack('<4sIII',f.read(16))
        assert label==b'MSH1' and width==vertex.itemsize
        raw=np.fromfile(f,dtype=vertex,count=n)
        faces=np.fromfile(f,dtype='<i4').reshape(-1,3)
    keys=raw['paint'][:,2:4]
    values,ids=np.unique(keys,axis=0,return_inverse=True)
    ids=ids.ravel()
    for idx,(k,w) in enumerate(values):
        mask=ids==idx
        start=np.cumsum(mask)-1
        tri=faces[mask[faces[:,0]]]
        assert mask[tri].all()
        sel=raw[mask]
        P=sel['position'].astype('d')
        C=sel['rgba'][:,:3].astype('d')
        N=sel['normal'].astype('d')
        A=sel['data'].astype('d')
        # Match geometric contact response, keeping sky and directional
        # shadows live for this inspection. CSS provides the game-view link.
        C*=np.sqrt(.68+.211*A[:,0]+.109*A[:,1])[:,None]
        addmesh('Group '+str(idx),P,start[tri],C,int(k),'01 Reference',sel['paint'][:,:2],A,N,weight=float(w))
    return data

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('items',nargs='*')
    cli.add_argument('--res',type=int,default=456)
    cli.add_argument('--samples',type=int,default=3)
    cli.add_argument('--view',default='0')
    cli.add_argument('--far-only',action='store_true')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    for name in args.items or names:
        for far in ((True,) if args.far_only else (False,True)):
            setup()
            parts=unpack(name+('Far' if far else ''))
            check(parts)
            store(name,parts,False)
            args.tag='lod1_' if far else 'lod0_'
            capture(name,args)
            print('PROOF',name,far,flush=True)
if __name__=='__main__':main()

