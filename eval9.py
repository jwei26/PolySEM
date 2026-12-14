from model import *
def old(k):
 a,m,dist,t=data(k);im=Image.new('L',a.shape[::-1]);dr=ImageDraw.Draw(im)
 for l in json.load(open('src/lines/'+k+'.json')):
  if not l['rim']:dr.line(list(map(tuple,l['xy'])),1,width=1)
 return skeletonize(np.array(im)>0)&(dist>3)
def measure(k,line):
 sl,dd,ok,q=sample(k);ok&=data(k[:3])[2][sl]>5
 l=line[sl];keep=ok[tuple(np.rint(q).astype(int).T)];q=q[keep]
 n=cKDTree(np.argwhere(l)).query(q)[0]
 return [round(100*(n<=2).mean(),1),round(100*(dd[ok&l]<=2).mean(),1)]
def paint(k,l,col):
 a,m,dist,t=data(k[:3]);sl,dd,ok,q=sample(k);a=a[sl]
 im=Image.fromarray(a.astype('uint8')).convert('RGB').resize((510,510));dr=ImageDraw.Draw(im)
 Y,X=np.where(l[sl])
 for y,x in zip(Y,X):
  cx=(x+.5)*510/a.shape[1];cy=(y+.5)*510/a.shape[0];dr.ellipse((cx-1.8,cy-1.8,cx+1.8,cy+1.8),fill=col)
 return im
if __name__=='__main__':
 rows=[]
 for k in ['B01','B02']:
  v=old(k);l,n=segment(k,np.load(k+'hold.npy'))
  for j in 'AB':
   u=k+j;rows.append([u,*measure(u,v),*measure(u,n)]);print(rows[-1])
   paint(u,v,'#ffce68').save(u+'old.png');paint(u,n,'#24ffdc').save(u+'pred.png')
 json.dump(rows,open('results.json','w'))
