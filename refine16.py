import numpy as np
import scipy.ndimage as nd
from skimage.measure import find_contours
from PIL import Image,ImageDraw
def align(a,m):
 if not m.any() or m.all():return m.copy()
 q=max(find_contours(np.pad(m,1),.5),key=len)[:-1]-1
 if len(q)<35:return m.copy()
 s=nd.gaussian_filter1d(q,4,axis=0,mode='wrap')
 dr=np.roll(s,-1,axis=0)-np.roll(s,1,axis=0)
 normal=np.c_[dr[:,1],-dr[:,0]]
 normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-4)
 if np.mean(nd.map_coordinates(m.astype(float),(q+normal*4).T,order=0))>.5:normal*=-1
 R=int(np.clip(np.sqrt(m.sum())*.045,6,23))
 t=np.arange(-R,R+1);pts=q[:,None]+normal[:,None]*t[None,:,None]
 smooth=nd.gaussian_filter(a,1.1)
 def sample(off):return nd.map_coordinates(smooth,np.moveaxis(pts+normal[:,None]*off,-1,0),order=1,mode='nearest')
 l,r=sample(-2),sample(2);li,ro=sample(-6),sample(6)
 scale=max(np.percentile(a[m],75)-np.percentile(a[~m],15),28)
 g=(l-r)/scale;ctx=(li-ro)/scale
 score=.66*np.clip(g,-.15,.85)+.35*np.clip(ctx,-.22,.85)+.12*np.clip((li-r)/scale,0,1)
 E= .95*((t-.35)/R)**2-score
 E=nd.gaussian_filter1d(E,1.45,axis=0,mode='wrap')
 jump=.065*(t[:,None]-t[None,:])**2
 p=np.zeros(len(t));idx=[]
 for row in np.tile(E,(2,1)):
  z=p[:,None]+jump;idx.append(z.argmin(0));p=z.min(0)+row
 j=p.argmin();v=[]
 for h in idx[::-1]:v.append(j);j=h[j]
 v=np.roll(np.array(v[::-1])[len(q)//2:len(q)//2+len(q)],len(q)//2)
 curve=nd.gaussian_filter1d(pts[np.arange(len(q)),v],1.25,axis=0,mode='wrap')
 tmp=Image.new('L',m.shape[::-1]);ImageDraw.Draw(tmp).polygon(list(map(tuple,np.rint(curve[:,::-1]).astype(int))),1)
 new=np.asarray(tmp)>0
 return new if .8*m.sum()<new.sum()<1.2*m.sum() else m.copy()

def dark_candidates(a,m,labels):
 # Very dark regions relative to the target, never automatically removed
 if not m.any():return []
 median=float(np.median(a[m]))
 low=min(56.,.42*median)
 score=np.bincount(labels.ravel(),weights=(a<low).ravel())/np.maximum(1,np.bincount(labels.ravel()))
 return (np.flatnonzero(score[1:]>.58)+1).tolist()
