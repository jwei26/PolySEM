import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,scipy.ndimage as nd,json
from PIL import Image,ImageDraw
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from pathlib import Path
def feat(a,d):
 F=[];mu=nd.gaussian_filter(a,d*.46);sd=np.sqrt(np.maximum(nd.gaussian_filter(a*a,d*.46)-mu**2,0)+16)
 for r in [.045,.095,.19,.32]:
  s=max(.74,r*d);g=lambda p:nd.gaussian_filter(a,s,order=p,mode='reflect')*s**sum(p)/sd
  x,y=g([0,1]),g([1,0]);u,v,t=g([2,0]),g([0,2]),g([1,1])
  D=np.hypot(u-v,2*t);M=np.hypot(x,y);b=nd.gaussian_filter(a,s)
  h=nd.gaussian_filter(x*x-y*y,s);j=nd.gaussian_filter(2*x*y,s)
  F.extend([(b-mu)/sd,M,u+v,D,np.hypot(h,j),nd.gaussian_filter(M,s)])
 return np.stack(F,-1).astype('f')
if __name__=='__main__':
 X=[];Y=[];rng=np.random.default_rng(13)
 for ver in [5,6,7]:
  for q in json.load(open(f'train/V{ver}-lines.json')):
   k=q['k'];d=dict(S01=22,S03=36,S04=26,S05=52,S06=35)[k[:3]]
   if ver==6 and k=='S06B':continue
   a=np.array(Image.open('train/'+k[:3]+'.png'),float)
   mask=Image.new('L',(a.shape[1],a.shape[0]));draw=ImageDraw.Draw(mask)
   for p in q['lines']:draw.line([tuple(z) for z in p],255,1)
   dist=nd.distance_transform_edt(np.asarray(mask)==0)
   pos=dist<=.046*d;neg=(dist>=d*.158)&(dist<d*.32)
   for factor in [.84,1.13]:
    f=feat(a,d*factor);z=f[pos];X.extend([z,f[neg][rng.choice(neg.sum(),len(z))]]);Y.extend([np.ones(len(z)),np.zeros(len(z))])
 X=np.concatenate(X);Y=np.concatenate(Y);sc=StandardScaler().fit(X)
 net=MLPClassifier((40,20),random_state=7,max_iter=180,tol=.00035,batch_size=512,alpha=.12).fit(sc.transform(X),Y)
 print(len(Y),net.loss_);np.savez('boundary.npz',mean=sc.mean_,sd=sc.scale_,**{f'w{i}':v for i,v in enumerate(net.coefs_)},**{f'b{i}':v for i,v in enumerate(net.intercepts_)})
