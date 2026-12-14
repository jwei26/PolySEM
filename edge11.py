from sweep import *
from skimage.graph import MCP_Geometric
from skimage.measure import label
from skimage.segmentation import relabel_sequential
def snap(a,m,radius=None):
 # Only consider a narrow signed distance band around the user selection.
 d=nd.distance_transform_edt(m)-nd.distance_transform_edt(~m)
 R=radius or max(4,min(a.shape)*.04)
 band=abs(d)<R+1.6
 grad=nd.gaussian_gradient_magnitude(a,1.35)
 strength=np.minimum(grad/(nd.gaussian_filter(grad,8)+.75),5)
 cost=1+strength**3;cost[~band]=np.inf
 def reach(sign):
  roots=np.argwhere((sign*d>=R)&band)
  return MCP_Geometric(cost).find_costs(roots)[0][band] if len(roots) else None
 u,v=reach(1),reach(-1)
 if u is None or v is None:return m
 z=np.sign(d);ok=np.isfinite(u)&np.isfinite(v)
 q=z[band].copy();q[ok]=(v[ok]-u[ok])/(u[ok]+v[ok]+.01)+d[band][ok]/R*.42;z[band]=q
 l,n=nd.label(nd.gaussian_filter(z,1.1)>0)
 if not n:return m
 return nd.binary_fill_holes(l==(np.bincount(l[m],minlength=n+1)[1:].argmax()+1))
def internal(L):
 m=L>0;out=np.zeros_like(m)
 for axis in (0,1):
  z=np.roll(L,1,axis);r=(L!=z)&m&(z>0)
  if axis:r[:,0]=0
  else:r[0]=0
  out|=r|np.roll(r,-1,axis)
 return out
def edgepart(p,r,m,dist,weight=.7,h=.07):
 # preserve V10 seeds and cost in the core
 g=nd.gaussian_filter
 alpha=np.clip((78-dist)/42,0,1)
 rp=r*weight+p*(1-weight)
 v=(1-alpha)*g(p,1.2)+alpha*g(rp,.95)
 vm=g(rp*m,1)/np.maximum(1e-5,g(m.astype(float),1))
 v=np.where(dist<=4,vm,v)
 core=g(1-g(p,1.2),1.8)*np.clip(dist/5,0,1)
 score=g((1-v)*m,1.35)/np.maximum(g(m.astype(float),1.35),.001)
 score*=np.clip(dist/2.5,0,1)
 def pts(f,hh,s,threshold):
  return peak_local_max(f,min_distance=s,exclude_border=False,labels=(h_maxima(f,hh)&(f>threshold)).astype('uint8'),p_norm=2)
 a=pts(core,.09,5,.31);b=pts(score,h,4,.28)
 a=a[dist[tuple(a.T)]>=65];b=b[dist[tuple(b.T)]<65]
 if len(a) and len(b):b=b[cKDTree(a).query(b)[0]>6]
 markers=np.vstack([a,b]);seed=np.zeros_like(m,int);seed[tuple(markers.T)]=np.arange(1,len(markers)+1)
 L=watershed(v,seed,mask=m,connectivity=2)
 seam=skeletonize(internal(L)&(nd.maximum_filter(v,3)>.32))
 return L,remove_small_objects(seam,max_size=4,connectivity=2)
def ref(k):
 a,m,d,t=data(k);p=.75*np.load('old/'+k+'cnn.npy')+.25*np.load('old/'+k+('hold' if k in ['B01','B02'] else 'new')+'.npy')
 r=np.load(k+'rim.npy');return a,m,d,p,r
def metrics(u,line,dist,lo,hi,include=False):
 sl,dd,ok,q=sample(u);D=dist[sl]
 ok&=(D>lo)&(D<=hi)
 l=line[sl];keep=ok[tuple(np.rint(q).astype(int).T)];q=q[keep]
 n=cKDTree(np.argwhere(l)).query(q)[0]
 return [round(float(100*(n<=2).mean()),1) if len(n) else None,round(float(100*(dd[ok&l]<=2).mean()),1) if (ok&l).any() else None,len(q),int((ok&l).sum())]
if __name__=='__main__':
 for k in ['B01','B02']:
  a,m,d,p,r=ref(k)
  for w,h in [(0,0),(.7,.07),(.95,.05),(.45,.05),(.8,.095)]:
   L,l=edgepart(p,r,m,d,w,h) if w else seg(p,m,d,1.2,1.8,.09,.32)
   print(k,w,L.max(),[metrics(k+'B',l,d,lo,hi)[:2] for lo,hi in [(0,5),(5,40),(0,65),(5,999)]],flush=True)
def outer(a,m):
 # Snap a close initial estimate toward a high-contrast silhouette, constrain turns.
 from skimage.measure import find_contours
 q=max(find_contours(np.pad(m,1),.5),key=len)[:-1]-1
 r=nd.gaussian_filter1d(q,4,axis=0,mode='wrap')
 v=np.roll(r,-1,axis=0)-np.roll(r,1,axis=0);normal=np.c_[v[:,1],-v[:,0]];normal/=np.maximum(.001,np.linalg.norm(normal,axis=1)[:,None])
 if nd.map_coordinates(m.astype(float),(q+normal*3).T,order=0).mean()>.5:normal*=-1
 t=np.arange(-12,13);pts=q[:,None]+normal[:,None]*t[None,:,None]
 b=nd.gaussian_filter(a,1.2)
 def sample(offset):return nd.map_coordinates(b,np.moveaxis(pts+normal[:,None]*offset,-1,0),order=1,mode='nearest')
 inside=sample(-2.4);outside=sample(2.4);g=inside-outside
 E=-np.clip(g,-5,110)*.65-np.maximum(0,50-outside)*.24+.32*t*t
 E+=np.where((sample(4)>65)|(g<10),.45*t*t,0)
 cost=(t[:,None]-t[None,:])**2*3.1
 prev=np.zeros(len(t));inds=[]
 for e in np.tile(E,(2,1)):
  z=prev[:,None]+cost
  back=z.argmin(0);prev=e+z.min(0);inds.append(back)
 j=prev.argmin();path=[]
 for ii in inds[::-1]:
  path.append(j);j=ii[j]
 path=np.array(path[::-1]);v=path[len(q)//2:len(q)//2+len(q)]
 curve=pts[np.arange(len(q)),np.roll(v,len(q)//2)]
 curve=nd.gaussian_filter1d(curve,1.5,axis=0,mode='wrap')
 mask=Image.new('L',a.shape[::-1]);ImageDraw.Draw(mask).polygon(list(map(tuple,np.rint(curve[:,::-1]).astype(int))),1)
 return np.asarray(mask)>0

def radial(a,m,predictor,factor=1.7):
 # Polar view in which projected particle thickness expands radially
 cy,cx=nd.center_of_mass(m);y,x=np.indices(m.shape)
 rho=np.hypot(y-cy,x-cx);R=rho[m].max()
 W=int(np.ceil(2*np.pi*(R-42)/4)*4);rows=int((R+22)*factor)
 theta=(np.arange(-48,W+48)*2*np.pi/W)[None]
 r=R+20-np.arange(min(rows,int(225*factor)))[:,None]/factor
 grid=[cy+r*np.sin(theta),cx+r*np.cos(theta)]
 aa=nd.map_coordinates(a,grid,order=1,mode='reflect');mm=nd.map_coordinates(m,grid,order=0)
 prob=predictor(aa,mm)
 return nd.map_coordinates(prob,[(R+20-rho)*factor,(np.arctan2(y-cy,x-cx)%(2*np.pi))*W/(2*np.pi)+48],order=1,mode='nearest')

def trim_background(a,m):
 # Reject dark material connected to the exterior, only in a narrow rim.
 g=nd.gaussian_filter(a,1.15);d=nd.distance_transform_edt(m)
 if m.all() or not m.any():return m
 core=np.median(g[m]);lo=np.percentile(g[~m],20)
 if core-lo<44:return m
 dark=g<min(lo+.34*(core-lo),.62*core)
 cut=nd.binary_propagation(dark & ~m,mask=dark&(d<.073*min(m.shape)))
 r=nd.binary_closing(m&~cut,iterations=2,border_value=0)&m
 r[d>0.073*min(m.shape)]=True
 l,n=nd.label(r)
 if n==0:return m
 r=l==np.argmax(np.bincount(l.ravel())[1:])+1
 return r if r.sum()>.88*m.sum() else m
