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
    colors=np.array([[0,0,0],[21,96,99],[183,220,218],[247,170,65],[165,176,188],[18,130,83],[245,48,33],[47,58,64],[181,199,213],[84,127,139]],np.float64)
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
base=[(1,'Press-base',(0,0,0))]
lid=[(2,'Press-lid',(0,0,18))]
plate=[(3,'Drywall-plate',(0,0,0))]
board=[(5,'Indicator-PCB',(30,21,8)),(6,'LED-5mm',(30,21,9.635))]+[(8,'M2x5',(x,y,9.6)) for x in [14,46] for y in [13,29]]+[(7,'Chip',(21,y,9.635)) for y in [18.5,23.5]]
def pins(z=0):return [(4,'Thumbtack',(x,y,z)) for x in [7,53] for y in [7,35]]
full=base+lid+board+plate+pins()
if __name__=='__main__':
    proj=render('rear',full,(-.42,-1.06,-1.04),(912,492))
    print('projection rear',proj([53,35,-8.94]),proj([7,7,-8.94]))
    proj=render('front',full,(.55,-.93,1.47),(912,492))
    print('projection front',proj([7,35,20.4]),proj([53,7,20.4]))
    proj=render('load',plate+pins(8.1)+[(9,'Loading-tray',(0,0,-13.4))],(.4,-1,1.18),(846,432))
    proj=render('inside',base+board,(.42,-.69,1.52),(810,412))


