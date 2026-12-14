from edge11 import *
from net import Small,predict_array,torch
import rimnet
def loadnet(name):
 n=Small();n.load_state_dict(torch.load(name,map_location='cpu',weights_only=True));return n.eval()
def calculate(a,m,models,prior=None,blend=False):
 main,rim,mlp=models
 y,x=np.indices(m.shape);cy,cx=nd.center_of_mass(m);d=nd.distance_transform_edt(m)
 p=prior if prior is not None else .75*predict_array(main,a,m)+.25*infer(features(a,m,d,np.arctan2(y-cy,x-cx)),mlp)
 z=radial(a,m,lambda aa,mm:rimnet.predict_array(rim,aa,mm))
 r=rimnet.predict_array(rim,a,m)
 if blend:p=.65*p+.35*r
 # Blend across the rim, polar strongest near the edge
 v=z*.65+r*.35
 L,line=edgepart(p,v,m,d,.60,.10)
 return L,line
def smooth_draw(a,paths):
 h,w=a.shape;img=Image.fromarray(a.astype('uint8')).convert('RGB').resize((w*3,h*3))
 for line,col in paths:
  v=nd.zoom(nd.gaussian_filter(line.astype('f'),.6),3,order=1,grid_mode=True,mode='nearest')
  img=Image.composite(Image.new('RGB',img.size,col),img,Image.fromarray(np.clip((v-.21)*1150,0,255).astype('uint8')))
 return img
def standard(k):
 a,m,d,p,r=ref(k);mm=m.copy()
 # existing V10 directional and CNN scores are frozen, B01 predicted from B02, B02 from B01
 key={'B01':'B02','B02':'B01'}.get(k,'both')
 L,line=calculate(a,mm,[None,loadnet(key+'rim.pt'),None],p)
 _,oldline=seg(p,m,d,1.2,1.8,.09,.32)
 paths=[oldline,line];rims=[find_boundaries(i,mode='inner') for i in [m,mm]]
 # Evaluate in identical reference windows using the old mask only for binning
 rows=[]
 if k in ('B01','B02'):
  for j in 'AB':
   for typ,lo,hi,fl in [('seam',0,5,paths),('seam',5,40,paths),('seam',0,65,paths),('seam',5,999,paths),('all',0,5,[p|q for p,q in zip(paths,rims)]),('all',0,65,[p|q for p,q in zip(paths,rims)])]:
    A,B=[metrics(k+j,s,d,lo,hi) for s in fl]
    if A[2]:rows.append([k+j,typ,lo,hi,*A,*B])
 for j in 'AB':
  x,y,r,b=boxes[k+j]
  sl=np.s_[y:b,x:r]
  for tag,l,f in zip(['base','new'],paths,rims):
   smooth_draw(a[sl],[(l[sl],'#19ffdc'),(f[sl],'#ffba28')]).save('panels/'+k+j+tag+'.png')
 smooth_draw(a,[(line,'#19ffdc'),(rims[1],'#ffba28')]).resize((len(a)*2,)*2).save('overlay/'+k+'.png')
 Image.fromarray(mm.astype('uint8')*255).save('region/'+k+'.png')
 Image.fromarray(line.astype('uint8')*255).save('trace/'+k+'.png')
 Image.fromarray(a.astype('uint8')).save('images/'+k+'.png')
 Image.fromarray(L.astype('uint16')).save('labels/'+k+'.png')
 return rows
if __name__=='__main__':
 import csv
 for path in 'region trace images labels panels overlay'.split():Path(path).mkdir(exist_ok=True)
 R=[]
 for i in range(1,6):
  rows=standard('B%02d'%i);R+=rows;print(rows,flush=True)
  with open('metric.csv','w') as f:
   out=csv.writer(f);out.writerow('window type dist_gt dist_lte V10coverage V10match nref n10 V11coverage V11match nref2 n11'.split());out.writerows(R)
