from sweep import *
import torch,torch.nn as nn,torch.nn.functional as T
torch.set_num_threads(3)
def layers(a,m):
 g=nd.gaussian_filter
 def norm(s):
  weight=g(m.astype(float),s)+1e-6
  mu=g(a*m,s)/weight
  return np.where(m,np.clip((a-mu)/np.sqrt(np.maximum(g(a*a*m,s)/weight-mu*mu,0)+12),-3,3),0)
 return np.stack([norm(3),norm(10),norm(23),np.clip(nd.distance_transform_edt(m)/24,0,1)],0)
def trainset():
 D={}
 for k in ['B01','B02']:
  a,m,d,t=data(k);f=layers(a,m)
  for u in ['A','B']:
   sl,dd,ok,q=sample(k+u)
   # Retain labels to the edge. The selection silhouette is handled separately.
   valid=ok*m[sl]*(1+1.2*np.exp(-d[sl]/30))
   D[k+u]=np.concatenate([f[:,sl[0],sl[1]],np.exp(-.5*(dd/1.45)**2)[None],valid[None]]).astype('f')
 return D
def block(a,b):
 return nn.Sequential(nn.Conv2d(a,b,3,padding=1,bias=False),nn.GroupNorm(4,b),nn.SiLU(),nn.Conv2d(b,b,3,padding=1,bias=False),nn.GroupNorm(4,b),nn.SiLU())
class Small(nn.Module):
 def __init__(self):
  super().__init__();self.a=block(4,12);self.b=block(12,20);self.c=block(20,28);self.d=block(48,20);self.e=block(32,12);self.last=nn.Conv2d(12,1,1)
 def forward(self,x):
  up=lambda x:T.interpolate(x,scale_factor=2,mode='bilinear',align_corners=False)
  a=self.a(x);b=self.b(T.avg_pool2d(a,2));c=self.c(T.avg_pool2d(b,2))
  d=self.d(torch.cat((b,up(c)),1));e=self.e(torch.cat((a,up(d)),1))
  return self.last(e)
def train(keys,D):
 torch.manual_seed(71);rng=np.random.default_rng(71)
 net=Small().to(memory_format=torch.channels_last);opt=torch.optim.AdamW(net.parameters(),lr=.002)
 for it in range(320):
  blocks=[]
  for _ in range(5):
   z=D[rng.choice(keys+[k for k in keys if k.endswith("B")])];size=int(rng.integers(58,98));y,x=rng.integers([0,0],np.array(z.shape[1:])-size)
   b=z[:,y:y+size,x:x+size];b=np.rot90(b,int(rng.integers(4)),axes=(1,2))
   if rng.random()<.5:b=b[:,:,::-1]
   b=torch.from_numpy(b.copy())[None]
   b=T.interpolate(b,size=(80,80),mode='bilinear',align_corners=False)
   b[:,:3]*=float(rng.uniform(.82,1.18));b[:,:3]+=torch.randn_like(b[:,:3])*.03
   blocks.append(b)
  B=torch.cat(blocks);y=B[:,4:5];valid=B[:,5:6];valid[:,:,:4]=0;valid[:,:,-4:]=0;valid[:,:,:,:4]=0;valid[:,:,:,-4:]=0
  out=net(B[:,:4].contiguous(memory_format=torch.channels_last));loss=(T.binary_cross_entropy_with_logits(out,y,reduction='none')*valid).sum()/valid.sum()
  opt.zero_grad();loss.backward();opt.step()
  if it==230:opt.param_groups[0]['lr']=.00055
  if it%90==0:print(keys,it,loss.item(),flush=True)
 return net.eval()
@torch.no_grad()
def predict(net,k):
 a,m,_,_=data(k);return predict_array(net,a,m)
@torch.no_grad()
def predict_array(net,a,m):
 f=layers(a,m);h,w=m.shape
 x=T.pad(torch.from_numpy(f).float()[None],(0,(-w)%4,0,(-h)%4),mode='reflect')
 return np.mean([torch.rot90(torch.sigmoid(net(torch.rot90(x,i,(2,3)))),-i,(2,3))[0,0,:h,:w].numpy() for i in range(4)],0)
if __name__=='__main__':
 D=trainset()
 for key,out in [('B02',['B01']),('B01',['B02']),('both',['B03','B04','B05'])]:
  net=train([k for k in D if key=='both' or k.startswith(key)],D)
  torch.save(net.state_dict(),key+'rim.pt')
  for k in out:np.save(k+'rim.npy',predict(net,k))
