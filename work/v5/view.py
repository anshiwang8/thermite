import numpy as np, math, trimesh as tm
from pathlib import Path
from numba import njit
import cv2
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
root=Path(__file__).resolve().parent
@njit(cache=True)
def raster(points,faces,norms,zbuf,nbuf,buff,material):
    h,w=zbuf.shape
    for j in range(len(faces)):
        a,b,c=faces[j]
        x0,y0,z0=points[a]
        x1,y1,z1=points[b]
        x2,y2,z2=points[c]
        dx1,dy1=x1-x0,y1-y0
        dx2,dy2=x2-x0,y2-y0
        det=dx1*dy2-dx2*dy1
        if det>=-1e-10: continue
        xlo=max(0,int(math.ceil(min(x0,x1,x2))))
        xhi=min(w-1,int(math.floor(max(x0,x1,x2))))
        ylo=max(0,int(math.ceil(min(y0,y1,y2))))
        yhi=min(h-1,int(math.floor(max(y0,y1,y2))))
        for y in range(ylo,yhi+1):
            for x in range(xlo,xhi+1):
                u=((x-x0)*dy2-(y-y0)*dx2)/det
                if u<-1e-6 or u>1.000001:continue
                v=(dx1*(y-y0)-dy1*(x-x0))/det
                if v<-1e-6 or u+v>1.000001:continue
                z=z0+u*(z1-z0)+v*(z2-z0)
                if z>=zbuf[y,x]:
                    zbuf[y,x]=z
                    buff[y,x]=material
                    for k in range(3):
                        n=norms[j,0,k]*(1-u-v)+norms[j,1,k]*u+norms[j,2,k]*v
                        nbuf[y,x,k]=n
@njit(cache=True)
def shade(Z,N,M,colors,bg,deltas):
    h,w=Z.shape
    out=np.empty((h,w,4),dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            m=M[y,x]
            if m==0:
                for k in range(3):out[y,x,k]=bg[k]
                out[y,x,3]=0;continue
            z=Z[y,x]
            nx,ny,nz=N[y,x]
            mag=max(1e-5,math.sqrt(nx*nx+ny*ny+nz*nz))
            nx/=mag;ny/=mag;nz/=mag
            key=max(0,-.54*nx-.65*ny+.536*nz)
            fill=max(0,.81*nx-.28*ny+.51*nz)
            rim=max(0,.44*nx-.84*ny-.31*nz)
            sheen=max(0,-.308*nx-.37*ny+.876*nz)
            diffuse=.58+.39*key+.18*fill+.19*rim+.045*nz-.06*ny
            spec=8*sheen**10+10*rim**4+8*(1-nz)**3
            if m==4 or m==8:
                diffuse=.47+.54*key+.25*fill+.10*rim+.03*nz
                spec=65*sheen**15+80*rim**8+40*(1-nz)**3+32*abs(ny)**10
            if m==23:spec=16*sheen**22+22*(1-nz)**3
            occ=0.
            for j in range(len(deltas)):
                dx,dy=deltas[j]
                sx=x+dx;sy=y+dy
                if sx<0 or sx>=w or sy<0 or sy>=h:continue
                dz=Z[sy,sx]-z
                if dz <=-10000:continue
                dot=nx*dx+ny*dy+nz*dz
                if dot<=.08: continue
                r2=dx*dx+dy*dy
                length=math.sqrt(r2+dz*dz)
                occ+=max(0,(dot-.08)/length-.045)*min(1,math.sqrt(r2)*7/length)
            shade=max(.36,1.-2.4*occ/len(deltas))
            for k in range(3):out[y,x,k]=max(0,min(255,int((colors[m,k]*diffuse+spec)*shade+.5)))
            out[y,x,3]=255
    return out
def unit(x):return x/np.linalg.norm(x)
@lru_cache(None)
def part(name):
    if name=="Edge-rail-R":
        p,f,n=part("Edge-rail");return p*[-1,-1,1],f,n*[-1,-1,1]
    m=tm.load_mesh(root/'mesh'/(name+'.stl'))
    fn=m.face_normals.copy()
    revidx=[[] for v in m.vertices]
    corners={}
    for j,face in enumerate(m.faces):
        for i,v in enumerate(face): revidx[v].append(j)
    normals=np.zeros((len(m.faces),3,3))
    for v,rows in enumerate(revidx):
        ns=fn[rows]
        sim=ns@ns.T>.91
        for idx,j in enumerate(rows):
            ni=np.where(m.faces[j]==v)[0][0]
            normals[j,ni]=unit(np.mean(ns[sim[idx]],axis=0))
    return m.vertices.copy(),m.faces.copy(),normals
def render(name,objs,view,box,over=2):
    bg=np.array([247,249,246],np.uint8)
    colors=np.array([[int(v[i:i+2],16) for i in (0,2,4)] for v in mat],np.float64)
    n=unit(np.array(view,dtype=float))
    r=unit(np.cross([0,1,0],n))
    u=unit(np.cross(n,r))
    basis=np.stack([r,-u,n]).T
    buf=[]
    for idx,namepart,origin in objs:
        xyz,faces,normals=part(namepart)
        buf.append((idx,(xyz+origin)@basis,faces,np.ascontiguousarray(normals@basis)))
    pos=np.vstack([x[1] for x in buf])
    center=(pos.min(axis=0)+pos.max(axis=0))/2
    w,h=np.array(box)*over
    scale=min((w-16)/np.ptp(pos[:,0]),(h-16)/np.ptp(pos[:,1]))
    mid=np.array([w/2,h/2,0])
    Z=np.full((h,w),-1e6,np.float32)
    N=np.zeros((h,w,3),np.float32)
    M=np.zeros((h,w),np.uint8)
    for idx,points,faces,norms in buf:raster(np.ascontiguousarray((points-center)*scale+mid),faces,norms,Z,N,M,idx)
    ast=np.arange(85)*2.4
    radii=np.geomspace(.12,6.5,len(ast))*scale
    delta=(np.stack([np.sin(ast),np.cos(ast)],axis=-1)*radii[:,None]).round().astype(np.int32)
    pic=Image.fromarray(shade(Z,N,M,colors,bg,delta))
    pic=pic.resize(box,Image.Resampling.LANCZOS)
    pic.save(root/(name+'.png'))
    print(name,pic.size,flush=True)
    return lambda pt:((np.array(pt)@basis-center)*scale+mid)[:2]/over

# materials paired with Inventor appearances, dimensions in mm
extra=['15212b','156154','a7b8c2','efb454','f5f2e5','ffb41b','182126','b86a3e','cc4934','eee9db','fdbb26','3287ad','e79717','0e232a','121b23','242430','404049','493b28','745437','b5b7b7','d3a032','f0e6cd']
mat=['000000','15575e','b1d4cf','f2a947','a8b7c4','177665','fb6746','343f49','b1bcc4','52858b','b58860','a2bf92','dfaf55','37434a','fcf3d8','e64234','3389ac','ffb119','182330','fad438','dce9e6','76afa7','efe6ce']+extra
def cid(v):return v if isinstance(v,int) else mat.index(v)
def groups():
 g={}
 def put(key,material,name,x=0,y=0,z=0,explode=0):
  g.setdefault(key,[]).append((cid(material),name,(x,y,z),explode))
 def kit(key,model,x,y,z,explode):
  for s in sorted((root/'mesh').glob(model+'-*.stl')):
   col=s.stem.split('-')[-1]
   if col in extra:put(key,col,s.stem,x,y,z,explode)
 put('chassis',1,'Chassis')
 put('dock',3,'Snap-dock',0,0,0,-1.65)
 put('lid',20,'Faceplate',0,0,22.4,3.15)
 for x in [8,110]:
  for y in [8,84]:
   put('pins',8,'Thumbtack',x,y,0,-1.65)
   put('lidfix',4,'M3x8',x,y,25.1,3.88)
 put('tray',9,'Radar-tray',0,0,5.4,.62)
 kit('radar','Radar',24,52,7.4,1.15)
 put('rails',2,'Radar-keeper',0,0,9,1.65)
 for x in [11,37]:
  for y in [37,67]:put('rfix',22,'Nylon-M2x10',x,y,11.4,2.43)
 for color,name in [(10,'Cap'),(7,'Chip'),(12,'Copper'),(5,'Laminate')]:
  put('board',color,'Interface-'+name,55,50,5.4,1.22)
 for x in [45.5,64.5]:
  for y in [31,69]:put('bfix',4,'M2x5',x,y,6.91,2.1)
 put('sled',9,'Compute-sled',0,0,5.4,.72)
 kit('cpu','Compute',91,50,7.8,1.6)
 for x in [83,99]:put('bolts',4,'S4',x,35.4,5.4,.40)
 for x in [73.5,108.5]:
  for y in [26,74]:put('sfix',4,'M2x5',x,y,7.8,1.22)
 kit('wire1','GroveB',0,0,0,1.22)
 kit('wire2','PigtailB',0,0,0,1.22)
 return g
def scene(keys,dist=0,offset={}):
 objs=[]
 for group in keys.split():
  for idx,name,(x,y,z),m in grouped[group]:
   objs.append((idx,name,(x,y,z+m*dist+offset.get(group,0))))
 return objs
grouped=groups()
radar='tray radar rails rfix'
compute='sled cpu bolts sfix'
inside='chassis dock pins '+radar+' board bfix '+compute
harness=' wire1 wire2'
closed=inside+' lid lidfix'
if __name__=='__main__':
 import sys
 files={
 'open':(scene(inside+harness),(.24,-.30,1),(1430,1100)),
 'closed':(scene(closed+harness),(.62,-.77,1.39),(1050,830)),
 'top':(scene(inside+harness),(0,0,1),(1350,1050)),
 'wall':(scene(closed+harness),(-.4,-.38,-1),(960,810)),
 'service':(scene(closed+' wire2',0,{'sled':24,'cpu':24,'bolts':24,'sfix':37}),(.7,-.24,.85),(1160,960)),
 'radar':(scene(radar,11),(.38,-.12,-1.1),(850,880)),
 'ctrl':(scene(compute,12),(.64,-.45,.87),(825,870)),
 'exploded':(scene(closed,14),(.58,-1.15,.86),(1320,1430)),
 'dock':(scene('dock pins'),(.44,-.38,1),(1040,850)),
 'elec':(scene('board cpu radar wire1 wire2'),(.25,-.3,1),(1050,850))}
 files['toprad']=(scene(radar),(0,0,1),(720,1010))
 files['bottomrad']=(scene('tray radar'),(0,0,-1),(720,1010))
 files['exrad']=(scene(radar,12),(.93,-.08,.76),(1000,820))
 files['excpu']=(scene(compute,20),(1,-.02,.84),(1000,820))
 files['bare']=(scene('chassis tray board bfix sled dock pins'),(0,0,1),(1350,1050))
 for what in (sys.argv[1:] or files):
  args=files[what]
  render(what,*args,over=2)

