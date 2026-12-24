"""Makes bc.js: a real place of 20 x 20 miles around 51.623674 N, 124.970856 W in British Columbia, for the simulator.

python3 make_bc.py WORKFOLDER        needs numpy, Pillow and access to the hosts below. Downloads about 300 MB the first time.

Sources, all free to use with credit:
- heights: Copernicus DEM GLO-30, (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved
- colours and water: Copernicus Sentinel-2 L2A, days 2019-08-07, 2021-08-11, 2022-08-09 and 2022-09-10 (before the forest fire); contains modified Copernicus Sentinel data 2019-2022
- forest, ice and lakes: ESA WorldCover 10 m 2021 v200, CC BY 4.0, (c) ESA WorldCover project, contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium

What is worked out here and not measured: the depth of all water, streams narrower than about 10 m (from the way water runs over the heights), the height of the forest (13 m, taken off the height model).
Invented for the look: the smaller bends of the rivers (up to some tens of metres beside the real bed) and the short pieces that join rivers with gaps in the data. Lakes, strips, houses and the edge of the map stay where they are.
flow.c works out which way all water runs. `make_bc.py WORKFOLDER flow` makes only the water again.
"""
import sys, os, io, time, heapq, zlib, base64, struct, ctypes, subprocess, tempfile, urllib.request, concurrent.futures as cf
from pathlib import Path
import numpy as np
from PIL import Image
LAT, LON = 51.623674, -124.970856
WORK = sys.argv[1]; HERE = Path(__file__).resolve().parent; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bc.js'); os.makedirs(WORK, exist_ok=True); os.chdir(WORK)

class Tif:
    def __init__(s, src):
        s.src=src; s.head=s.get(0,65536) if src.startswith('http') else open(src,'rb').read(65536); h=s.head; assert h[:2]==b'II',h[:4]; s.big=h[2]==43
        p=struct.unpack_from('<Q' if s.big else '<I',h,8 if s.big else 4)[0]; s.ifds=[]
        while p and p<len(h): t,p=s.ifd(p); s.ifds.append(t)
    def get(s,a,n):
        if not s.src.startswith('http'):
            with open(s.src,'rb') as f: f.seek(a); return f.read(n)
        for k in range(4):
            try:
                r=urllib.request.Request(s.src,headers={'Range':f'bytes={a}-{a+n-1}'}); return urllib.request.urlopen(r,timeout=40).read()
            except Exception as e: err=e
        raise err
    def ifd(s,p):
        n=struct.unpack_from('<Q' if s.big else '<H',s.at(p,8),0)[0]; p+=8 if s.big else 2; L=20 if s.big else 12; b=s.at(p,n*L+8); t={}
        for i in range(n):
            tag,ty=struct.unpack_from('<HH',b,i*L); c=struct.unpack_from('<Q' if s.big else '<I',b,i*L+4)[0]; f,z={1:('B',1),2:('s',1),3:('H',2),4:('I',4),5:('II',8),11:('f',4),12:('d',8),13:('I',4),16:('Q',8),17:('q',8)}.get(ty,('B',1)); o=i*L+(12 if s.big else 8); size=c*z
            raw=b[o:o+size] if size<=(8 if s.big else 4) else s.at(struct.unpack_from('<Q' if s.big else '<I',b,o)[0],size); t[tag]=raw if f=='s' else struct.unpack('<'+f*c,raw)
        return t,struct.unpack_from('<Q' if s.big else '<I',b,n*L)[0]
    def at(s,p,n): return s.head[p:p+n] if p+n<=len(s.head) else s.get(p,n)
    def window(s,r0,c0,r1,c1,level=0):
        full=[t for t in s.ifds if t.get(262,(1,))[0]!=4]; t=full[level]; W,H=t[256][0],t[257][0]; tw,th=t[322][0],t[323][0]; b=t.get(277,(1,))[0]; bits=t[258][0]; fmt=t.get(339,(1,))[0]; pred=t.get(317,(1,))[0]; comp=t[259][0]; planar=t.get(284,(1,))[0]; assert comp in(8,32946) and (planar==1 or b==1),(comp,planar)
        dt={(8,1):'u1',(16,1):'<u2',(16,2):'<i2',(32,3):'<f4'}[bits,fmt]; ax=-(-W//tw); out=np.zeros((r1-r0,c1-c0,b),dt)
        def one(q):
            i,j=q; k=i*ax+j; n=t[325][k]
            if not n: return
            raw=np.frombuffer(zlib.decompress(s.get(t[324][k],n)),'u1'); by=bits//8
            if pred==3: a=np.cumsum(raw.reshape(th,-1).reshape(th,tw*by,b),1,dtype='u1').reshape(th,by,tw*b)[:,::-1]; a=np.ascontiguousarray(a.transpose(0,2,1)).view(dt).reshape(th,tw,b)
            else:
                a=raw.view(dt).reshape(th,tw,b)
                if pred==2: a=np.cumsum(a,1,dtype=dt)
            y,x=i*th,j*tw; A,B=max(r0,y),min(r1,y+th); C,D=max(c0,x),min(c1,x+tw); out[A-r0:B-r0,C-c0:D-c0]=a[A-y:B-y,C-x:D-x]
        todo=[(i,j) for i in range(r0//th,(r1-1)//th+1) for j in range(c0//tw,(c1-1)//tw+1)]
        with cf.ThreadPoolExecutor(8) as ex: list(ex.map(one,todo))
        return out
    def geo(s): t=s.ifds[0]; sx,sy=t[33550][:2]; q=t[33922]; return q[3]-q[0]*sx,q[4]+q[1]*sy,sx,sy
class tm:
    a=6378137.;f=1/298.257223563;n=f/(2-f);A=a/(1+n)*(1+n*n/4+n**4/64);e=(f*(2-f))**.5
    al=[n/2-2*n*n/3+5*n**3/16,13*n*n/48-3*n**3/5,61*n**3/240];be=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480];de=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15]
    @staticmethod
    def fwd(lat,lon,lon0,k=1.):
        e,A=tm.e,tm.A;p=np.radians(lat);l=np.radians(np.asarray(lon)-lon0);s=np.sin(p);t=np.sinh(np.arctanh(s)-e*np.arctanh(e*s));x=np.arctan2(t,np.cos(l));y=np.arcsinh(np.sin(l)/np.hypot(t,np.cos(l)));N=x+0;E=y+0
        for j,c in enumerate(tm.al,1):N=N+c*np.sin(2*j*x)*np.cosh(2*j*y);E=E+c*np.cos(2*j*x)*np.sinh(2*j*y)
        return k*A*N,k*A*E
    @staticmethod
    def inv(N,E,lon0,k=1.):
        A=tm.A;x0=np.asarray(N)/(k*A);y0=np.asarray(E)/(k*A);x=x0+0;y=y0+0
        for j,c in enumerate(tm.be,1):x=x-c*np.sin(2*j*x0)*np.cosh(2*j*y0);y=y-c*np.cos(2*j*x0)*np.sinh(2*j*y0)
        q=np.arcsin(np.sin(x)/np.cosh(y));lat=q+0
        for j,c in enumerate(tm.de,1):lat=lat+c*np.sin(2*j*q)
        return np.degrees(lat),lon0+np.degrees(np.arctan2(np.sinh(y),np.cos(x)))

def fetch(what):          # only the square that is needed
    if what=='wc':
        t=Tif('https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N51W126_Map.tif'); x,y,sx,sy=t.geo(); r0,r1=int((y-51.79)/sy),int((y-51.46)/sy); c0,c1=int((-125.23-x)/sx),int((-124.71-x)/sx); a=t.window(r0,c0,r1,c1)[...,0]; np.savez_compressed('wc.npz',a=a,g=[x+c0*sx,y-r0*sy,sx,sy]); print(a.shape,dict(zip(*np.unique(a,return_counts=True))))
    else:
        N,E=tm.fwd(LAT,LON,-123.,.9996); E+=500000; day,sat=what.split('/')[:2]; base=f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/10/U/CC/{int(day[:4])}/{int(day[4:6])}/{sat}_10UCC_{day}_{what.split('/')[3]}_L2A/'; o={}
        for b in what.split('/')[2].split(','):
            t=Tif(base+b+'.tif'); x,y,sx,sy=t.geo(); r0,r1=int((y-N-17200)/sy),int((y-N+17200)/sy); c0,c1=int((E-17200-x)/sx),int((E+17200-x)/sx); a=t.window(r0,c0,r1,c1); o[b]=a; o[b+'_g']=np.array([x+c0*sx,y-r0*sy,sx,sy])
        np.savez_compressed(f's2_{day}.npz',**o); print(day,{k:v.shape for k,v in o.items() if '_g' not in k},a.mean())
def heights():
    for l in (125,126):
        if not os.path.exists(f'dem{l}.tif'): q=f'Copernicus_DSM_COG_10_N51_00_W{l}_00_DEM'; urllib.request.urlretrieve(f'https://copernicus-dem-30m.s3.amazonaws.com/{q}/{q}.tif',f'dem{l}.tif')

def resample():          # everything on one square grid, x north, z east
    N0,_=tm.fwd(LAT,LON,LON)
    def grid(n,cell): c=(np.arange(n)-(n-1)/2)*cell; X,Z=np.meshgrid(c,c,indexing='ij'); return tm.inv(N0+X,Z,LON)
    def cub(a,r,c):                                   # Catmull-Rom
        i=np.floor(r).astype(int);j=np.floor(c).astype(int);u=r-i;v=c-j;w=lambda t:[.5*(-t**3+2*t*t-t),.5*(3*t**3-5*t*t+2),.5*(-3*t**3+4*t*t+t),.5*(t**3-t*t)]
        U,V=w(u),w(v);o=0
        for p in range(4):
            for q in range(4): o=o+a[np.clip(i+p-1,0,a.shape[0]-1),np.clip(j+q-1,0,a.shape[1]-1)].astype(float)*((U[p]*V[q])[...,None] if a.ndim==3 else U[p]*V[q])
        return o
    d=[Tif(f'dem{l}.tif') for l in (126,125)]; g=[t.geo() for t in d]; print('dem',g,[t.ifds[0][256] for t in d])
    big=np.concatenate([t.window(0,0,t.ifds[0][257][0],t.ifds[0][256][0])[...,0] for t in d],1); x0,y0,sx,sy=g[0]
    la,lo=grid(1025,32); H=cub(big,(y0-la)/sy-.5,(lo-x0)/sx-.5); np.save('H.npy',H.astype('f4')); print('heights',H.min(),H.max(),'middle',H[512,512],'corners lat',la[0,0],la[-1,-1])
    ii=np.unravel_index(H.argmax(),H.shape);print('top at',la[ii],lo[ii])
    la,lo=grid(3072,32768/3072)
    Nn,E=tm.fwd(la,lo,-123.,.9996);E=E+500000
    P=[]
    for k in ('20210811','20190807','20220809','20220910'):
        z=np.load(f's2_{k}.npz');gx,gy,sx,sy=z['TCI_g'];r=(gy-Nn)/sy-.5;c=(E-gx)/sx-.5;ri,ci=np.clip(np.round(r).astype(int),0,3439),np.clip(np.round(c).astype(int),0,3439);P.append((z['TCI'][ri,ci],z['B08'][ri,ci,0]))
        if k=='20210811':sw=z['B11'][np.clip(ri//2,0,1719),np.clip(ci//2,0,1719),0];sc=z['SCL'][np.clip(ri//2,0,1719),np.clip(ci//2,0,1719),0]
    rgb=np.median(np.stack([p[0] for p in P]),0).astype('u1');nir=np.median(np.stack([p[1] for p in P]),0)
    w=np.load('wc.npz');gx,gy,sx,sy=w['g'];wc=w['a'][np.round((gy-la)/sy-.5).astype(int),np.round((lo-gx)/sx-.5).astype(int)]
    np.savez('img.npz',rgb=rgb,nir=nir.astype('f4'),swir=sw,scl=sc,wc=wc)
def build():          # water, streams, forest
    t0=time.time(); say=lambda *a:print(round(time.time()-t0,1),*a,flush=True)
    z=np.load('img.npz'); rgb=z['rgb'].astype('f4')/255*.3558; nir=z['nir']/1e4; sw=z['swir']/1e4; wc=z['wc']; H=np.load('H.npy').astype('f8'); n=3072; N=1025; c=32768/n
    def up(A):
        p=np.clip((np.arange(n)+.5)*c/32,0,1023.999); i=p.astype(int); f=(p-i).astype('f4'); A=A.astype('f4'); B=A[i]*(1-f)[:,None]+A[i+1]*f[:,None]; return B[:,i]*(1-f)+B[:,i+1]*f
    def down(A):                                      # mean of the 32 m square around each point of the coarse grid
        P=np.pad(A.astype('f4'),2,mode='edge'); q=np.zeros((N,N),'f4')
        for a,wa in ((0,.5),(1,1),(2,1),(3,.5)):
            for b,wb in ((0,.5),(1,1),(2,1),(3,.5)): q+=wa*wb*P[a:a+3*N,b:b+3*N][::3,::3]
        return q/9
    def blur(A,r):
        for ax in (0,1):
            P=np.cumsum(np.pad(A,[(r+1,r) if k==ax else (0,0) for k in (0,1)],mode='edge'),ax,dtype='f8'); A=((P[2*r+1:]-P[:-2*r-1]) if ax==0 else (P[:,2*r+1:]-P[:,:-2*r-1]))/(2*r+1)
        return A
    # the height model sees the tops of the trees: take the forest off, softly
    _r=rgb; _v=(nir-_r[...,0])/(nir+_r[...,0]+1e-4); can=down(((wc==10)&(_v>.42)).astype('f4')*np.clip((.115-_r.mean(2))/.055,.35,1)); H=H-13*blur(can,1); print('forest height taken off, mean',13*can.mean())
    gx,gz=np.gradient(H,32.); sl=np.hypot(up(gx),up(gz)); R,G,B=rgb.transpose(2,0,1); ndwi=(G-nir)/(G+nir+1e-4); ndvi=(nir-R)/(nir+R+1e-4)
    sure=((wc==80)&(sl<.12)&(ndwi>.1))|((ndwi>.30)&(sl<.10)&(nir<.10)); may=(ndwi>.12)&(nir<.17)&(sl<.45)&(rgb.max(2)<.33)
    milk=(wc==80)&(ndwi>.15)&(sl<.09); sure|=milk; may|=milk
    # grow the sure water into what may be water, then drop small spots
    w=sure&may
    for _ in range(14):
        q=w.copy(); q[1:]|=w[:-1]; q[:-1]|=w[1:]; q[:,1:]|=w[:,:-1]; q[:,:-1]|=w[:,1:]; w=q&may
    lab=np.zeros((n,n),'i4'); sizes=[0]; Y,X=np.nonzero(w)
    for y,x in zip(Y.tolist(),X.tolist()):
        if lab[y,x]: continue
        k=len(sizes); lab[y,x]=k; Q=[(y,x)]; m=0
        while Q:
            a,b=Q.pop(); m+=1
            for d in (-1,0,1):
                for e in (-1,0,1):
                    p,r=a+d,b+e
                    if 0<=p<n and 0<=r<n and w[p,r] and not lab[p,r]: lab[p,r]=k; Q.append((p,r))
        sizes.append(m)
    sizes=np.array(sizes); hi=up(H); 
    mean=lambda A:np.bincount(lab.ravel(),A.ravel(),len(sizes))/np.maximum(1,np.bincount(lab.ravel(),minlength=len(sizes)))
    mw,mn,ms=mean(ndwi),mean(nir),mean(sl); real=(mw>.42)|(mean(milk)>.7)|((mn<.035)&(ms<.12)); sizes=np.where(real,sizes,0)
    for k in np.argsort(-np.array(sizes))[:0]: pass
    keep=sizes>=22; w=keep[lab]&w; say('water spots',keep.sum(),'pixels',w.sum())
    f=np.clip((ndwi+.05)/.5,0,1)
    def dist(m,K):                                    # distance in metres to the pixels in m, up to K steps
        d=np.where(m,0,1e4).astype('f4')
        for _ in range(K):
            for a,b,s in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)):
                A=(slice(max(a,0),n+min(a,0)),slice(max(b,0),n+min(b,0))); C=(slice(max(-a,0),n+min(-a,0)),slice(max(-b,0),n+min(-b,0))); np.minimum(d[A],d[C]+s*c,out=d[A])
        return d
    loc=ndwi-blur(ndwi,6); flat=sl<.075; low=hi<1250; thin=(loc>.16)&flat&low&(ndwi>-.62)&(nir<.26)&~w&(hi>0); 
    q=blur(thin.astype('f4'),9); lab2=np.zeros((n,n),'i4'); Y,X=np.nonzero(thin); ext=[(0,0)]
    for y,x in zip(Y.tolist(),X.tolist()):
        if lab2[y,x]: continue
        k=len(ext); lab2[y,x]=k; Q=[(y,x)]; a0=a1=y; b0=b1=x; m=0
        while Q:
            a,b=Q.pop(); m+=1; a0=min(a0,a);a1=max(a1,a);b0=min(b0,b);b1=max(b1,b)
            for d in (-2,-1,0,1,2):
                for e in (-2,-1,0,1,2):
                    p,r=a+d,b+e
                    if 0<=p<n and 0<=r<n and thin[p,r] and not lab2[p,r]: lab2[p,r]=k; Q.append((p,r))
        ext.append((max(a1-a0,b1-b0),m))
    ext=np.array(ext); long_=(ext[:,0]>28); thin=thin&long_[lab2]; say('thin rivers',long_.sum(),thin.sum())
    out=dist(w,14); ins=dist(~w,14); V=np.where(w,-np.minimum(8,.45+(ins-c*.5)*.115),(out-c*.6)*.12); tout=dist(thin,30); tin=dist(~thin,3); V=np.minimum(V,np.where(thin,-(.35+.05*tin),(tout-c*.55)*.10)); say('distances')
    # ---- where the water runs: fill the hollows, follow the way out, add up the land that drains there
    wl=down(w)>.34; Hb=H-14*(down(w)>.12)-10*wl-9*(down(thin)>.10); h=Hb.ravel().tolist(); seen=bytearray(N*N); order=[]; to=[-1]*(N*N); hp=[]
    for i in range(N):
        for k in {i,i*N,i*N+N-1,(N-1)*N+i}:
            if not seen[k]: seen[k]=1; heapq.heappush(hp,(h[k],k))
    nb=(N,-N,1,-1,N+1,N-1,1-N,-N-1)
    while hp:
        v,k=heapq.heappop(hp); order.append(k); i,j=divmod(k,N)
        if i in (0,N-1) or j in (0,N-1): nn=[k+a for a in nb if 0<=k+a<N*N and abs((k+a)%N-j)<2]
        else: nn=[k+a for a in nb]
        for m in nn:
            if not seen[m]: seen[m]=1; to[m]=k; u=h[m]; u=v+1e-4 if u<=v else u; h[m]=u; heapq.heappush(hp,(u,m))
    A=np.ones(N*N); 
    for k in reversed(order):
        if to[k]>=0: A[to[k]]+=A[k]
    say('flow, largest area km2',A.max()*1024/1e6)
    km=A*1024/1e6; stream=km>1.6; fill=np.array(h)
    # ---- lines of the streams, smoothed, drawn on the fine grid
    ups=np.zeros(N*N,'i4'); 
    for k in order:
        if stream[k] and to[k]>=0: ups[to[k]]+=1
    heads=[k for k in order if stream[k] and ups[k]==0]; done=set(); lines=[]
    for k in sorted(heads,key=lambda k:-km[k]):
        L=[k]; done.add(k)
        while to[k]>=0:
            k=to[k]; L.append(k)
            if k in done: break
            done.add(k)
        if len(L)>4: lines.append(L)
    level=np.full(N*N,np.nan); dd=np.full((n,n),1e3,'f4'); rng=np.random.default_rng(5)
    for L in lines:
        L=np.array(L); P=np.stack([L//N,L%N],1).astype('f8'); a=km[L]
        y=np.minimum.accumulate(H.ravel()[L]); r=5; ys=np.convolve(np.pad(y,r,mode='edge'),np.ones(2*r+1)/(2*r+1),'valid'); ys=np.minimum.accumulate(np.minimum(ys,y+1.5)); level[L]=np.where(np.isnan(level[L]),ys,level[L])
        Q=P.copy(); 
        for _ in range(3): Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
        t=np.arange(0,len(Q)-1,.12); i=t.astype(int); u=(t-i)[:,None]; q=(Q[i]*(1-u)+Q[i+1]*u)*3-.5; d0=np.clip(.78+.50*np.log10(a[i]/1.6),.78,2.1); fall_=np.abs(np.gradient(ys))[i] if len(ys)>1 else 0*t; q+=np.stack([np.sin(t*1.1+7*P[0,0])+.6*np.sin(t*.47+P[0,1]),np.cos(t*.83+3*P[0,1])+.6*np.sin(t*.39+P[0,0])],1)*np.clip(1.25-fall_*.25,.45,1.25)[:,None]
        for (py,px),d in zip(q,d0):
            iy,ix=int(round(py)),int(round(px))
            y0,y1,x0,x1=max(iy-2,0),min(iy+3,n),max(ix-2,0),min(ix+3,n)
            if y0>=y1 or x0>=x1: continue
            yy,xx=np.ogrid[y0:y1,x0:x1]; e=np.hypot(yy-py,xx-px)*c*.12-d; np.minimum(dd[y0:y1,x0:x1],e,out=dd[y0:y1,x0:x1])
    say('streams',len(lines),'lines')
    ice=(rgb.min(2)>.24)|(wc==70); dd=np.where(ice&(hi>1700),1e3,dd)          # no open stream on a glacier
    nearw=out<45; dd=np.where(nearw&~w,np.maximum(dd,V*.6),dd); seenr=blur((tout<60).astype('f4'),16)>.30; dd=np.where(seenr&(hi<1250),np.maximum(dd,V),dd)          # beside a river that the photo shows, the photo decides
    V=np.minimum(V,dd); 
    # ---- heights: lakes level, rivers without bumps
    W=np.full((N,N),-9999.); Hn=H.copy(); big=np.nonzero(sizes>=90)[0]; li=lab[np.clip(np.arange(N)*3-1,0,n-1)][:,np.clip(np.arange(N)*3-1,0,n-1)]; names=[]
    for k in big:
        m=li==k
        if m.sum()<4: continue
        ys=H[m]; 
        if np.percentile(ys,90)-np.percentile(ys,10)<6: q=float(np.percentile(ys,30)); W[m]=q; Hn[m]=q; names.append((int(sizes[k]),round(q),*[round(float(v)) for v in ((np.nonzero(m)[0].mean()-512)*32,(np.nonzero(m)[1].mean()-512)*32)]))
    print('lakes',sorted(names,reverse=True)[:16])
    lv=level.reshape(N,N); hasl=~np.isnan(lv)&(W<-999); num=np.where(hasl,lv,0.); den=hasl.astype('f8'); target=np.zeros((N,N)); wt=np.zeros((N,N))
    for r,g in ((0,1.),(1,.8),(2,.35)):
        a=blur(num,r) if r else num; b=blur(den,r) if r else den; ok=(b>1e-9)&(wt==0); target[ok]=(a[ok]/b[ok]); wt[ok]=g
    wt[W>-999]=0; cut=np.minimum(Hn,Hn*(1-wt)+target*wt); Hn=np.where((wt>0),np.maximum(cut,Hn-14),Hn)
    for m in [(W>-999)]:                              # the shore is never lower than the lake
        lvl=np.where(m,W,-9e3); s=lvl.copy()
        for a in (-1,0,1):
            for b in (-1,0,1): s=np.maximum(s,np.roll(lvl,(a,b),(0,1)))
        Hn=np.where((s>-999)&~m,np.maximum(Hn,s+.25),Hn)
    dep=np.minimum(-down(np.minimum(V,0)),8); Hn=np.where(W>-999,W-np.maximum(dep,.4),Hn)
    # ---- forest
    lum=rgb.mean(2); tree=(wc==10)&(ndvi>.42); den_=tree*np.clip((.115-lum)/.055,.3,1); wood=down(den_); wood=np.clip((wood-.06)*1.12,0,1); dry=down((V>.9)); wood*=np.clip(dry*1.3-.3,0,1)
    fm=rgb[tree].mean(0); say('forest colour',fm,'rock',rgb[wc==60].mean(0),'grass',rgb[wc==30].mean(0),'wood share',(wood>.4).mean())
    lush=down(np.where(V<.3,0,np.clip((ndvi-.25)/.60,0,1)).astype('f4')); moist=(nir-sw)/(nir+sw+1e-4); damp=down(np.clip((moist+.10)/.55,0,1).astype('f4')); print('lush',np.percentile(lush,[10,50,90]).round(2),'damp',np.percentile(damp,[10,50,90]).round(2))          # near infrared: how strongly plants grow; short-wave infrared: how much water is in them
    np.savez('built.npz',lush=lush,damp=damp,H=Hn,W=W,V=V,wood=wood,ice=down(ice&(V>.5)),tree=tree)
def flow(src='built.npz'):          # which way the water runs, how fast and how steeply: out of the heights, with flow.c
    lib=str(Path(tempfile.mkdtemp())/'flow.so'); subprocess.run(['gcc','-O3','-shared','-fPIC',str(HERE/'flow.c'),'-o',lib,'-lm'],check=True); C=ctypes.CDLL(lib); ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    z=np.load(src); V=z['V']; n=3072; c=32768/n; g=np.maximum(z['H'],z['W']).astype('f4'); wet=(V<-.05)          # what is drawn as water
    p=np.clip((np.arange(n)+.5)*c/32,0,1023.999); i=p.astype(int); f=(p-i).astype('f4'); B=g[i]*(1-f)[:,None]+g[i+1]*f[:,None]; G=np.ascontiguousarray(B[:,i]*(1-f)+B[:,i+1]*f).astype('f4')
    def blur(A,r):
        for ax in (0,1): A=np.moveaxis(A,ax,0); q=np.cumsum(np.pad(A,((r+1,r),(0,0)),mode='edge'),0,dtype='f8'); A=np.moveaxis((q[2*r+1:]-q[:-2*r-1])/(2*r+1),0,ax)
        return np.ascontiguousarray(A).astype('f4')
    near=np.empty((n,n),'f4'); C.inside(ptr(np.ascontiguousarray(~wet).astype('u1')),n,ptr(near)); to=np.empty(n*n,'i4'); area=np.empty(n*n,'f4'); C.flood(ptr(np.ascontiguousarray(G-26*wet-6*np.clip(-V,0,2)-22*np.clip(1-near*c/330,0,1)*(G<1600)).astype('f4')),n,ptr(to),ptr(area)); m=np.ascontiguousarray(wet).astype('u1')
    # rivers must not stop on their way: where trees or gravel hide them from the satellite, they go on along the lowest way
    big=area.reshape(n,n)*(c*c/1e6); ice=np.repeat(np.repeat(z['ice'],3,0),3,1)[:n,:n]>.4; join=np.zeros((n,n),'u1'); print('pieces joined',C.bridges(ptr(m),ptr(to),ptr(area),ctypes.c_float(.9e6/c/c),n,ptr(join))); size=np.where((join>0)&~ice&(G<1700),np.clip(.80+.40*np.log10(np.maximum(big,1.6)/1.6),.8,1.7),0).astype('f4'); line=size>0; far=np.empty((n,n),'f4'); C.inside(ptr(np.ascontiguousarray(~line).astype('u1')),n,ptr(far))
    wide=size.copy()
    for a,b in ((0,1),(1,0),(0,-1),(-1,0))*3: wide=np.maximum(wide,np.roll(wide,(a,b),(0,1)))
    add=blur(blur(np.minimum(far,9),1),1)*c*.12-.62-blur(wide,1); V=np.where(wide>0,np.minimum(V,add),V).astype('f4'); was=wet.mean(); wet=(V<.1); m=np.ascontiguousarray(wet).astype('u1'); print('rivers joined: water from',was,'to',wet.mean())
    ins=np.empty((n,n),'f4'); C.inside(ptr(m),n,ptr(ins)); core=np.empty((n,n),'f4'); C.inside(ptr(np.ascontiguousarray(ins*c<62).astype('u1')),n,ptr(core)); t=np.clip((core*c-95)/60,0,1); lake=1-t*t*(3-2*t)          # wide water is a lake, right up to its shore
    dx,dy,fall=(np.empty((n,n),'f4') for _ in range(3)); C.ways(ptr(to),ptr(m),ptr(G),n,9,ptr(dx),ptr(dy),ptr(fall)); l=np.maximum(np.hypot(dx,dy),1e-3); w=wet.astype('f4'); q=[dx/l*w,dy/l*w,fall/c*w]; k=w
    for _ in range(2): q=[blur(a,2) for a in q]; k=blur(k,2)          # smooth, and a little out over the banks
    q=[np.where(k>1e-3,a/np.maximum(k,1e-3),0) for a in q]; l=np.maximum(np.hypot(q[0],q[1]),1e-3); fall=np.clip(q[2],0,1)*(1-lake); run=np.clip(.30+4.2*np.sqrt(fall),0,1)*(1-lake)+.02*lake; run*=np.clip(l*1.6,0,1); out=np.stack([128+127*q[0]/l*run,128+127*q[1]/l*run,255*np.sqrt(fall)],2)
    a=k[::2,::2]+k[1::2,::2]+k[::2,1::2]+k[1::2,1::2]; out=[(out[x::2,y::2]*k[x::2,y::2][...,None]) for x in (0,1) for y in (0,1)]; out=np.where(a[...,None]>1e-3,sum(out)/np.maximum(a,1e-3)[...,None],np.array([128,128,0])); out=np.clip(np.round(out),0,255).astype('u1'); out[...,:2]=out[...,:2]//4*4; out[...,2]=out[...,2]//6*6
    np.savez_compressed('flow.npz',flow=out,to=to.reshape(n,n),area=area.reshape(n,n),lake=lake,V=V); print('flow: water',wet.mean(),'lake',(lake>.5)[wet].mean())
KEEP = [[2487,3954,360],[1012,3208,270],[9959,10381,260],[11590,10951,260],[12814,15070,310],[8763,8589,210],[3328,-3479,270],[15452,3466,270],[4946,-7751,270],[14149,-4846,230],[-4177,-3827,260],[-8024,6226,310],[2356,3964,190],[1826,3027,190],[1977,3076,190],[1751,3184,190],[1615,3618,190],[16072,19969,190],[16735,20196,190],[16700,20421,190],[16577,20168,190],[15569,20142,190],[15506,19982,190]]          # x, z, radius in metres: runways and houses, where nothing may move
def bend():          # rivers that look alive: near the valley floor everything (heights, water, colours, trees) is shifted a little to and fro, so the rivers wind and no straight piece is left. Not measured, only for the look
    n=3072; c=32768/n; z=dict(np.load('built.npz')); f=np.load('flow.npz'); V=f['V']; r=np.load('img.npz')['rgb']; rng=np.random.default_rng(11); H=np.maximum(z['H'],z['W']).astype('f4')
    def big(a): return np.asarray(Image.fromarray(a.astype('f4'),'F').resize((n,n),Image.BICUBIC))
    def noise(wave): k=int(32768/wave*2); a=big(rng.standard_normal((k,k))); return a/a.std()
    def blur(A,q):
        for ax in (0,1): A=np.moveaxis(A,ax,0); t=np.cumsum(np.pad(A,((q+1,q),(0,0)),mode='edge'),0,dtype='f8'); A=np.moveaxis((t[2*q+1:]-t[:-2*q-1])/(2*q+1),0,ax)
        return A.astype('f4')
    g=blur(H,3); sl=np.hypot(*np.gradient(g,32.)); flat=big(np.clip((.16-sl)/.13,0,1)); still=blur((f['lake']>.3).astype('f4'),5); w=np.clip(1-3.5*blur(still,4),0,1)
    y=np.arange(n)*c-16384+c/2; wk=np.ones((n,n),'f4')
    for x,q,R in KEEP: i=slice(*np.clip([int((x-3520-R-320+16384)/c),int((x-3520+R+320+16384)/c)],0,n)); j=slice(*np.clip([int((q-4512-R-320+16384)/c),int((q-4512+R+320+16384)/c)],0,n)); d=np.hypot(y[i][:,None]-(x-3520),y[j][None]-(q-4512)); wk[i,j]=np.minimum(wk[i,j],np.clip((d-R)/300,0,1))
    w=w*wk*np.minimum(1,np.minimum.outer(np.minimum(y+16384,16384-y),np.minimum(y+16384,16384-y))/500); D=[]
    for _ in (0,1): D.append(w*((26+20*flat)*noise(820)+(11+11*flat)*noise(330)+(4.5+2.5*flat)*noise(135)+1.8*noise(60))/c)
    Y,X=np.mgrid[0:n,0:n].astype('f4'); Y+=D[0]; X+=D[1]; print('bent: shift in metres, middle and largest',float(np.median(np.hypot(*D))*c),float(np.hypot(*D).max()*c))
    def pick(A,Y,X):
        m=A.shape[0]; Y=np.clip(Y,0,m-1.001); X=np.clip(X,0,m-1.001); a=Y.astype('i4'); b=X.astype('i4'); u=Y-a; v=X-b
        if A.ndim>2: u=u[...,None]; v=v[...,None]
        return (A[a,b]*(1-u)+A[a+1,b]*u)*(1-v)+(A[a,b+1]*(1-u)+A[a+1,b+1]*u)*v
    V=pick(V,Y,X); soft=np.clip(1-np.abs(V)/2.2,0,1)*w; V=V+soft*(.17*noise(95)+.13*noise(48)); z['V']=V.astype('f4'); np.savez('bent.npz',rgb=np.clip(np.round(pick(r.astype('f4'),Y,X)),0,255).astype('u1'))
    k=np.clip((np.arange(1025)*32)/c-.5,0,n-1); i=np.round(k).astype(int); dy,dx=(blur(q,1)[np.ix_(i,i)]*c/32 for q in D); a,b=np.mgrid[0:1025,0:1025].astype('f4'); lake=z['W']>-999
    for q in ('H','wood','ice','lush','damp'): o=z[q]; t=pick(o.astype('f4'),a+dy,b+dx); z[q]=np.where(lake,o,t)
    m=z['W'].copy(); s=np.where(lake,m,-9e3)
    for p in (-1,0,1):
        for q in (-1,0,1): s=np.maximum(s,np.roll(np.where(lake,m,-9e3),(p,q),(0,1)))
    z['H']=np.where((s>-999)&~lake,np.maximum(z['H'],s+.25),z['H']); np.savez('built2.npz',**z)
def depths(V,lake):          # lakes get deeper toward the middle: a shallow shelf along the shore, a steep side, a wide floor. Nobody measured it; wide lakes in valleys carved by ice are usually deep. Rivers keep their depth
    n=3072; c=32768/n; lib=str(Path(tempfile.mkdtemp())/'flow.so'); subprocess.run(['gcc','-O3','-shared','-fPIC',str(HERE/'flow.c'),'-o',lib,'-lm'],check=True); C=ctypes.CDLL(lib); wet=np.ascontiguousarray(V<-.05).astype('u1'); d=np.empty((n,n),'f4'); C.inside(wet.ctypes.data_as(ctypes.c_void_p),n,d.ctypes.data_as(ctypes.c_void_p)); d*=c
    k=16; m=n//k; wide=d.reshape(m,k,m,k).max((1,3))          # half the width of the lake around here, in metres
    for a,b in ((0,1),(1,0),(0,-1),(-1,0))*4: wide=np.maximum(wide,.93*np.roll(wide,(a,b),(0,1)))
    for a in (0,1): wide=(np.roll(wide,1,a)+wide+np.roll(wide,-1,a))/3
    up=lambda a:np.asarray(Image.fromarray(a.astype('f4'),'F').resize((n,n),Image.BICUBIC)); rng=np.random.default_rng(5); noise=lambda w:up(rng.standard_normal((int(32768/w*2),)*2))
    wide=np.maximum(up(wide),8); most=np.minimum(.17*wide**.9,39)*(1+.10*noise(420)+.05*noise(150)); shelf=np.clip(9+7*noise(260),3,30); s=np.clip((d-shelf)/np.maximum(.62*wide-shelf,14),0,1); bowl=np.minimum(d*.10,1.6)+most*np.sin(s*np.pi/2)**1.25
    e=np.clip((np.clip(lake,0,1)-.25)/.5,0,1)*np.clip((-V-.5)/1.5,0,1); return np.where(wet>0,-np.clip(-V*(1-e)+np.maximum(bowl,.6)*e,.05,40),V)
def coded(V):          # one byte: above the water and down to 2 m in steps of 6 cm, further down in steps that grow, to 40 m. depth() in terrain.js and shaders.js reads it back
    d=np.maximum(-V-2,0); a=.00355; s=np.where(d>0,(-.0625+np.sqrt(.0625**2+4*a*d))/(2*a),0); return np.clip(np.round(np.where(V>-2,128+16*V,96-s)),0,255).astype('u1')
def pack():
    z=np.load('built2.npz'); q=np.load('img.npz'); H,W,V=z['H'],z['W'],np.load('flow.npz')['V']; r=np.load('bent.npz')['rgb'].astype('f4')/255; wc=q['wc']
    R,G,B=r.transpose(2,0,1); wet=V<.3; t=np.clip((B/np.maximum(R,.02)-1.06)/.35,0,1)*((wc==60)|(wc==70)|(wc==100))*~wet; l=r.mean(2)*(1+.75*t); r=np.where(t[...,None]>0,r*(1-t[...,None])+l[...,None]*np.array([.97,1.,1.03])*t[...,None],r)
    im=Image.fromarray((np.sqrt(np.clip(r,0,1))*255).astype('u1')); b=io.BytesIO(); im.save(b,'JPEG',quality=84,subsampling=2,optimize=True); jpg=b.getvalue()
    def delta(a):                                     # what is left after a guess from three neighbours: small numbers pack well
        a=a.astype('i4'); d=a.copy(); d[1:]-=a[:-1]; d[:,1:]-=a[:,:-1]; d[1:,1:]+=a[:-1,:-1]; return d.astype('<i2')
    def z_(a): return base64.b64encode(zlib.compress(a,9)).decode()
    def planes(d): b=d.view('u1').reshape(-1,2); return b[:,0].tobytes()+b[:,1].tobytes()
    h=np.round((H-700)*4); w=np.where(W>-999,np.round((W-700)*4),-9999); deep=depths(V,np.load('flow.npz')['lake']); v=coded(deep); print('deepest water',deep.min(),'lakes, middle',np.median(deep[deep<-3])); np.save('deep.npy',deep)
    P=dict(h=z_(planes(delta(h))),w=z_(planes(delta(w))),v=z_(v.tobytes()),wood=z_((z['wood']*255).astype('u1').tobytes()),ice=z_((z['ice']*255).astype('u1').tobytes()),lush=z_((np.round(z['lush']*31)*8).astype('u1').tobytes()),damp=z_((np.round(z['damp']*31)*8).astype('u1').tobytes()),flow=z_(np.load('flow.npz')['flow'].transpose(2,0,1).tobytes()),photo='data:image/jpeg;base64,'+base64.b64encode(jpg).decode())
    print({k:round(len(s)/1e6,2) for k,s in P.items()})
    open(OUT,'w').write("/* A real place: 20 x 20 miles around 51.623674 N, 124.970856 W in British Columbia. Made by make_bc.py. See there for the sources and their licences. */\nwindow.X1BC = {"+',\n'.join(f"{k}: '{s}'" for k,s in P.items())+"};\nif (typeof module !== 'undefined') module.exports = window.X1BC;\n")
if not os.path.exists('wc.npz'): fetch('wc')
for d,s,b,k in (('20210811','S2B','TCI,B08,B11,SCL',1),('20190807','S2A','TCI,B08',1),('20220809','S2B','TCI,B08',0),('20220910','S2A','TCI,B08',0)):
    if not os.path.exists(f's2_{d}.npz'): fetch(f'{d}/{s}/{b}/{k}')
if 'flow' not in sys.argv: heights(); resample(); build()
if 'pack' not in sys.argv: flow(); bend(); flow('built2.npz')
pack()          # with the word flow: only the water again, with the word pack: only the depth of the lakes and the file
