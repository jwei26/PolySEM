from refine16 import align,dark_candidates
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
from net import Small,predict_array,torch
from sweep import seg,features,infer,np,nd
from PIL import Image,ImageDraw,ImageOps
from http.server import BaseHTTPRequestHandler,HTTPServer
import base64,io,webbrowser,json,threading,colorsys
from skimage.segmentation import find_boundaries
from skimage.morphology import skeletonize
cnn=Small();cnn.load_state_dict(torch.load('both.pt',map_location='cpu',weights_only=True));cnn.eval()
mlp=dict(np.load('direction.npz'))
from run11 import calculate,loadnet,outer,snap,trim_background
from palette import paint
rim=loadnet('bothrim.pt');mixed=loadnet('mixed.pt');trial=loadnet('trial14.pt');new16=loadnet('trial16.pt');new15=loadnet('trial15.pt');new17=loadnet('trial17.pt');new19=loadnet('trial19.pt')
def png(a):
 b=io.BytesIO();Image.fromarray(a).save(b,format='PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def run(req):
 im=Image.open(io.BytesIO(base64.b64decode(req['im'].split(',')[1])))
 if im.width*im.height>20000000:raise ValueError('请先裁到 2000 万像素以内')
 im=im.convert('L');P=req['poly'];mk=Image.new('L',im.size)
 if len(P)<3:raise ValueError('请沿球边至少点三处')
 ImageDraw.Draw(mk).polygon(list(map(tuple,P)),255)
 x,y,r,b=mk.getbbox();w=max(r-x,b-y)
 if w<60:raise ValueError('选区太小，请用更清晰的图')
 pad=int(.1*w);box=(max(0,x-pad),max(0,y-pad),min(im.width,r+pad),min(im.height,b+pad))
 crop=im.crop(box);S=min(820/max(crop.size),520/w*float(req['scale']))
 size=tuple(max(12,round(z*S)) for z in crop.size)
 a=np.array(crop.resize(size,Image.Resampling.LANCZOS),float);m=np.array(mk.crop(box).resize(size,Image.Resampling.NEAREST))>0
 adjust=req.get('adjust',True)
 if adjust:
  new=snap(a,m)
  if not (new[[0,-1]].any() or new[:,[0,-1]].any()):new=trim_background(a,outer(a,new))
  if req.get('tight'):new=align(a,m)
  if .78*m.sum()<new.sum()<1.22*m.sum():m=new
 lab,line=calculate(a,m,[cnn,new19 if req.get('v19') else new17 if req.get('v17') else new16 if req.get('v16') else new15 if req.get('v15') else trial if req.get('trial') else mixed if req.get("mixed") else rim,mlp],blend=req.get('blend',False))
 def back(v):
  out=Image.new('I',im.size);out.paste(Image.fromarray(v.astype('int32')).resize(crop.size,Image.Resampling.NEAREST),box[:2]);return np.array(out)
 ok=np.bincount(lab.ravel())>=25;ok[0]=False;L=back((ok.cumsum()*ok)[lab]);ball=(back(m)>0 if adjust else np.array(mk)>0);L[~ball]=0
 good=np.unique(L);L=np.searchsorted(good,L)+(0 if good[0]==0 else 1);n=int(L.max())
 if not n:raise ValueError('未检出候选，请更换尺度或选区')
 if n>65535:raise ValueError('候选过多，请缩小选区')
 rgb=np.array(im.convert('RGB'));fill=rgb.copy()
 x0,y0,x1,y1=box
 fill[y0:y1,x0:x1]=np.array(paint(np.asarray(crop),L[y0:y1,x0:x1])[0])
 trace=back(nd.maximum_filter(line.astype(float),max(3,int(1.8*S))))>0
 rgb[trace&(L>0)]=[0,250,203]
 rgb[find_boundaries(ball,mode='inner')]=[255,188,50]
 return dict(dark=dark_candidates(np.asarray(im),ball,L),pick=png(np.stack([L%256,L//256,L*0],-1).astype("uint8")),mask=png(ball.astype('uint8')*255),lines=png(rgb),color=png(fill),labels=png(L.astype('uint16')),n=n)
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path!='/':return self.send_error(404)
  self.reply(Path('ui.html').read_bytes(),'text/html; charset=utf-8')
 def reply(self,b,t):
  self.send_response(200);self.send_header('Content-Type',t);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):
  if self.path not in ('/predict','/labels') or self.headers.get('Origin')!='http://127.0.0.1:'+str(self.server.server_port) or self.headers.get('Content-Type')!='application/json':return self.send_error(403)
  try:
   n=int(self.headers['Content-Length'])
   if not 0<n<90000000:raise ValueError('图像数据过大')
   req=json.loads(self.rfile.read(n))
   if self.path=='/labels':
    pic=Image.open(io.BytesIO(base64.b64decode(req['packed'].split(',')[1])))
    if pic.width*pic.height>20000000:raise ValueError('尺寸超过上限')
    packed=np.array(pic.convert('RGB'),dtype='uint16')
    ans=dict(png=png(packed[:,:,0]+packed[:,:,1]*256))
   else:ans=run(req)
  except Exception as err:ans={'error':str(err)}
  self.reply(json.dumps(ans).encode(),'application/json')
def self_test():
 import sys
 im=Image.open('B04.png').convert('L')
 w,h=im.size
 pts=[[int(w*x),int(h*y)] for x,y in [(.2,.2),(.8,.2),(.8,.8),(.2,.8)]]
 req=dict(im=png(np.array(im)),poly=pts,adjust=False,v16=True,blend=True,scale=1)
 out=run(req)
 lab=np.array(Image.open(io.BytesIO(base64.b64decode(out['labels'].split(',')[1]))))
 if lab.shape!=(h,w) or lab.max()!=out['n'] or not out['n'] or '/predict' not in Path('ui.html').read_text(encoding='utf8'):
  raise RuntimeError('Broken model or resources')
 print('PASS B04 / V16:',out['n'],flush=True)

if __name__=='__main__':
 import sys,multiprocessing
 multiprocessing.freeze_support()
 if '--self-test' in sys.argv:
  self_test()
  sys.exit(0)
 server=HTTPServer(('127.0.0.1',0),Handler);url='http://127.0.0.1:'+str(server.server_port);print(url,flush=True);webbrowser.open(url);server.serve_forever()
