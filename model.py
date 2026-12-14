from learn import *
from skimage.morphology import skeletonize,remove_small_objects
from skimage.segmentation import watershed,find_boundaries
from scipy.special import expit
from scipy.spatial import cKDTree
boxes=json.load(open('boxes.json'))
def read(p):return np.array(Image.open(p),float)
def data(k):
 a=read('src/'+k+'.png');m=read('src/edge/'+k+'.png')>0
 cy,cx=nd.center_of_mass(m);y,x=np.indices(a.shape);theta=np.arctan2(y-cy,x-cx)
 distance=nd.distance_transform_edt(m)
 return a,m,distance,theta
def features(a,m,dist,theta):
 base=feat(a,26)
 F=[np.clip(dist/160,0,1),np.minimum(dist/32,1)]
 G=nd.gaussian_filter
 for s in [1.3,3,6]:
  b=G(a,s);u=G(a,s,order=[0,1]);v=G(a,s,order=[1,0]);z=u*u+v*v
  mu=G(a,16);sd=np.sqrt(np.maximum(0,G(a*a,16)-mu*mu)+12)
  rx=u*np.cos(theta)+v*np.sin(theta);ry=v*np.cos(theta)-u*np.sin(theta)
  F.extend([s*rx/sd,s*np.abs(ry)/sd])
  for r in [5,13]:
   h=G(u*u-v*v,r);j=G(2*u*v,r);power=G(z,r)+.08
   F.extend([np.hypot(h,j)/power,(h*np.cos(2*theta)+j*np.sin(2*theta))/power,((u*u-v*v)*h+2*u*v*j)/(power*(z+.08))])
  phi=.5*np.arctan2(G(2*u*v,5),G(u*u-v*v,5));Y,X=np.indices(a.shape)
  for length in [4,9]:
   for l in [phi,phi+np.pi/2]:
    f=lambda w:nd.map_coordinates(b,[Y+w*np.sin(l),X+w*np.cos(l)],order=1,mode='nearest')
    U,V=f(length)-b,f(-length)-b;F.extend([(U+V)/sd,abs(U-V)/sd])
 return np.concatenate([base,np.stack(F,-1)],axis=-1).astype('f')
def sample(k):
 x,y,r,b=boxes[k];sl=np.s_[y:b,x:r];mask=read(k+'mask.png')>0
 sk=skeletonize(nd.binary_closing(mask,iterations=1));h,w=mask.shape
 yy,xx=np.where(sk);q=np.c_[(yy+.5)*(b-y)/h-.5,(xx+.5)*(r-x)/w-.5]
 Y,X=np.indices((b-y,r-x));dd=cKDTree(q).query(np.stack([Y,X],-1))[0]
 ok=(X>=3)&(X<r-x-3)&(Y>=3)&(Y<b-y-3)
 if k=='B01A':ok&=X>=47
 return sl,dd,ok,q
def fit(keys,F):
 rng=np.random.default_rng(8);XX=[];YY=[]
 for k in keys:
  for j in 'AB':
   sl,dd,ok,q=sample(k+j);f=F[k][sl];ok&=data(k)[2][sl]>4
   pos=f[(dd<1.45)&ok];neg=f[(dd>3.7)&(dd<11)&ok]
   XX.extend([pos,neg[rng.choice(len(neg),len(pos))]]);YY.extend([np.ones(len(pos)),np.zeros(len(pos))])
 X=np.concatenate(XX);Y=np.concatenate(YY)
 sc=StandardScaler().fit(X);net=MLPClassifier((24,12),max_iter=45,alpha=.7,random_state=81,batch_size=256,tol=.0015,n_iter_no_change=6).fit(sc.transform(X),Y)
 print(keys,len(X),net.n_iter_,flush=True)
 return dict(mean=sc.mean_,sd=sc.scale_,**{f'w{i}':v for i,v in enumerate(net.coefs_)},**{f'b{i}':v for i,v in enumerate(net.intercepts_)})
def infer(f,model):
 z=((f-model['mean'])/model['sd']).astype('f')
 for i in range(3):
  z=z@model['w'+str(i)]+model['b'+str(i)]
  if i<2:z=np.maximum(z,0)
 return expit(z[...,0])
def segment(k,p):
 a,m,dist,theta=data(k)
 g=nd.gaussian_filter;v=g(p,1.5)
 score=g(1-v,2.1)*np.clip(dist/6,0,1)
 from skimage.morphology import h_maxima
 from skimage.feature import peak_local_max
 pts=peak_local_max(score,min_distance=6,exclude_border=False,labels=(h_maxima(score,.10)&(score>.39)).astype('uint8'))
 seed=np.zeros_like(m,int);seed[tuple(pts.T)]=np.arange(1,len(pts)+1)
 l=watershed(v,seed,mask=m,connectivity=2);line=skeletonize(find_boundaries(l)&(dist>3)&(nd.maximum_filter(v,3)>.39))
 return l,remove_small_objects(line,min_size=5,connectivity=2)
if __name__=='__main__':
 F={k:features(*data(k)) for k in ['B01','B02']}
 for k,other in [('B01','B02'),('B02','B01')]:
  p=infer(F[k],fit([other],F));np.save(k+'hold.npy',p)
 model=fit(['B01','B02'],F);np.savez('direction.npz',**model)
 for k in ['B03','B04','B05']:
  p=infer(features(*data(k)),model);np.save(k+'new.npy',p)
