"""Measure screen-space agreement between LODs and clear sight lines to each
spring / waterfall. No rendered images, old geometry or editor required.
"""
import json
from Survey import ART, ASSET, DEST, VERTEX, np, struct
import cv2
cv2.setNumThreads(1)
def read(name):
 raw=(ASSET/(name+'.meshbin')).read_bytes()
 header,n,t,stride=struct.unpack_from('<4s3I',raw)
 stream=np.frombuffer(raw,VERTEX,n,16)
 ix=np.frombuffer(raw,'<u4',3*t,16+40*n).reshape(-1,3)
 return stream,ix
def seen(stream,ix,eye,cuts):
 solid=ix[stream['tex'][ix[:,0],2]<187]
 points=stream['p'][solid].astype('f8')-eye
 zs=points[:,:,2]
 assert np.min(zs)>0
 z=1/zs
 xx=points[:,:,0]*z
 yy=points[:,:,1]*z
 x0,x1,x2=xx.T;y0,y1,y2=yy.T
 left=xx.min(1);right=xx.max(1);low=yy.min(1);high=yy.max(1)
 det=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
 front=abs(det)>1e-12
 vis=[]
 for x,y,d in cuts-eye:
    i=np.flatnonzero(front&(left<=x/d)&(right>=x/d)&(low<=y/d)&(high>=y/d))
    dx=x/d-x2[i];dy=y/d-y2[i]
    a=((y1[i]-y2[i])*dx+(x2[i]-x1[i])*dy)/det[i]
    b=((y2[i]-y0[i])*dx+(x0[i]-x2[i])*dy)/det[i]
    k=(a>=0)&(b>=0)&(a+b<=1)
    zz=a*z[i,0]+b*z[i,1]+(1-a-b)*z[i,2]
    vis.append(not np.any(zz[k]>1/(d-.025)))
 return np.array(vis,dtype=bool)
def sheets(stream):
 main=stream[(stream['tex'][:,2]==188)&(stream['tex'][:,3]<.79)]
 ends=np.where(np.diff(main['tex'][:,1])<0)[0]+1
 for leg in np.split(main,ends):
   seq=leg[leg['tex'][:,1]>=0]
   ranks=[]
   for v in np.unique(seq['tex'][:,1]):
     centre=seq[seq['tex'][:,1]==v]['p'].mean(0)
     if centre[1]>.451:ranks.append(centre)
   yield np.array(ranks)

def silhouette(stream,ix,angle,aimY,threshold,pixels=512):
  eye=np.array([threshold*np.sin(angle),4.,-threshold*np.cos(angle)])
  f=np.array([0.,aimY,0.])-eye
  f=f/np.linalg.norm(f)
  right=np.cross(np.array([0.,1.,0.]),f);right/=np.linalg.norm(right)
  up=np.cross(f,right)
  projected=(stream['p']-eye)@np.stack([right,up,f]).T
  xy=projected[:,:2]/projected[:,2:3]*pixels*.89+pixels*.5
  mask=np.zeros((pixels,pixels),'u1')
  tris=np.ascontiguousarray(np.rint(xy[ix]*8).astype('i'))
  for p in tris:cv2.fillConvexPoly(mask,p,1,shift=3)
  return mask>0
def compare(target,y,threshold,angle):
    a=silhouette(*read(target),angle,y,threshold)
    b=silhouette(*read(target+'Far'),angle,y,threshold)
    return {'overlap':round(float((a&b).sum()/(a|b).sum()),5),'relativeArea':round(float(b.sum()/a.sum()),5),'pixels':int(a.sum())}

def main():
    log={}
    wells=json.loads((ART/'Fumarole.json').read_text('utf8'))['nozzles']
    for target,aim,threshold in [('Acid',16,86),('Nimbus',2,86),('Fumarole',6,58)]:
        overlap=[compare(target,aim,threshold,v) for v in [0.,-.52,.61,2.8]]
        log[target]={'views':overlap}
        print(target,[(p['overlap'],p['relativeArea']) for p in overlap])
        for tag in [target,target+'Far']:
            stream,ix=read(tag)
            if target=='Acid':
                legs=list(sheets(stream))
                watchers=[(0.,4.,-33.),(-19.,8.,-22.),(0.,14.,-101.)]
            elif target=='Fumarole':
                legs=[]
                for k in wells:
                    h=np.linspace(0,5.*(k['width']+k['depth']),82)
                    c=np.array([k['x'],k['y'],k['z']])+np.outer(h,[.146,1.,0.])
                    legs.append(c)
                watchers=[(0.,3.,-25.),(14.,12.,-24.),(0.,14.,-101.)]
            else:continue
            assert len(legs)==5
            visibility=[]
            for eye in watchers:
                row=[float(seen(stream,ix,np.array(eye),leg).mean()) for leg in legs]
                visibility.append(row)
            log[target]['sight'+tag]=visibility
            print(tag,'minimum samples visible %.3f, main %.3f'%(np.min(visibility),np.min(np.array(visibility)[:,0])))
            assert np.min(visibility)>.876
            if target=='Acid':
                assert min(visibility[0])==1.0
    (DEST/'coverage.json').write_text(json.dumps(log,indent=2),'utf8')
    for key in log:
        assert min(s['overlap'] for s in log[key]['views'])>.96
if __name__=='__main__':main()
