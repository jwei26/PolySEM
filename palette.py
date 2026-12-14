import colorsys,numpy as np
from PIL import Image
def paint(a,L):
 pal=np.array([colorsys.hsv_to_rgb(i*.618034%1,.84,1) for i in range(int(L.max())+1)])*255
 rgb=np.repeat(a[:,:,None].astype(float),3,axis=2)
 m=L>0;rgb[m]=rgb[m]*.66+pal[L[m]]*.34
 b=np.zeros_like(m);b[1:]=L[1:]!=L[:-1];b[:,1:]|=L[:,1:]!=L[:,:-1];b&=m
 rgb[b]=rgb[b]*.82+248*.18
 return Image.fromarray(np.rint(rgb).astype('uint8')),pal,[]
