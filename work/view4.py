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
            if m==6:spec=155*sheen**22+22*(1-nz)**3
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
    colors=np.array([[0,0,0],[21,96,99],[183,220,218],[247,170,65],[165,176,188],[18,130,83],[245,48,33],[47,58,64],[181,199,213],[85,139,159],[171,130,89],[139,163,73],[243,190,65],[58,69,75],[252,244,219],[214,50,46],[55,146,200],[255,176,25],[23,34,44],[255,210,43]],np.float64)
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
    ast=np.arange(128)*2.4
    radii=np.geomspace(.12,6.5,len(ast))*scale
    delta=(np.stack([np.sin(ast),np.cos(ast)],axis=-1)*radii[:,None]).round().astype(np.int32)
    pic=Image.fromarray(shade(Z,N,M,colors,bg,delta))
    pic=pic.resize(box,Image.Resampling.LANCZOS)
    pic.save(root/(name+'.png'))
    print(name,pic.size,flush=True)
    return lambda pt:((np.array(pt)@basis-center)*scale+mid)[:2]/over
base=[(1,'Housing',(0,0,0))]
lid=[(2,'Lid4',(0,0,18))]
plate=[(3,'Drywall-plate',(0,0,0))]
def pins(z=0):return [(4,'Thumbtack',(x,y,z)) for x in [7,53] for y in [7,35]]
screws=[(8,'M2x5',(x,y,10.71)) for x in [15,45] for y in [9,33]]

electronics=[(i,n,(30,21,9.2)) for i,n in [(5,'wPCB'),(7,'wIC'),(10,'wCap'),(11,'wCu')]]
module=[(i,n,(27.5,21,3.8)) for i,n in [(7,'vSenPCB'),(12,'vSenGold'),(13,'vSenChip'),(8,'vSenTin'),(14,'vSenSocket')]]
rails=[(9,'Keeper',(30,9,5.2)),(9,'KeeperUp',(30,33,5.2))]
radio=[(i,'Radio-'+s,(28,21,20.4)) for s,i in zip(['efb454','ffb41b','15212b','a7b8c2','f5f2e5','156154'],[12,17,18,8,14,5])]
bolts=[(4,'S4',(42.6,y,18)) for y in (13,29)]
loop=[(i,'Harness-'+s,(0,0,0)) for s,i in zip(['2672ab','e29716','c13928','bc723b','182126','f5f2e5','ffc114','273b43'],[16,3,15,10,7,14,19,13])]
core=plate+pins()+base+rails+module+screws+electronics
def lift(items,dz):return [(i,s,(x,y,z+dz)) for i,s,(x,y,z) in items]
render('closed4',core+loop+lid+radio+bolts,(.55,-.99,1.38),(1050,840))
render('open4',core+loop,(.48,-.68,1.9),(840,570))
render('stack4',plate+pins()+base+lift(module,12)+lift(rails,21)+lift(screws,40)+lift(electronics,31)+lift(lid+bolts,55)+lift(radio,70),(.47,-1.2,.56),(1060,1460))

