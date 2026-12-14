from eval9 import *
from skimage.morphology import h_maxima
from skimage.feature import peak_local_max
def seg(p,m,dist,s=1.1,t=1.45,h=.063,cut=.4):
 g=nd.gaussian_filter;v=g(p,s)
 score=g(1-v,t)*np.clip(dist/5,0,1)
 pts=peak_local_max(score,min_distance=5,exclude_border=False,labels=(h_maxima(score,h)&(score>.31)).astype('uint8'),p_norm=2)
 seed=np.zeros_like(m,int);seed[tuple(pts.T)]=np.arange(1,len(pts)+1)
 l=watershed(v,seed,mask=m,connectivity=2)
 line=skeletonize(find_boundaries(l)&(dist>3)&(nd.maximum_filter(v,3)>cut))
 return l,remove_small_objects(line,max_size=4,connectivity=2)
if __name__=='__main__':
 for k in ['B01','B02']:
  a,m,d,t=data(k);p=np.load('old/'+k+'hold.npy')
  for s,f,h in [(1.1,1.45,.063),(1,1.3,.04),(1.2,1.8,.075)]:
   l,line=seg(p,m,d,s,f,h)
   print(k,s,l.max(),np.array([measure(k+j,line) for j in 'AB']))
