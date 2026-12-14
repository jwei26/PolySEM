from pathlib import Path
import sys,sysconfig,subprocess,os,shutil,hashlib
root=Path(__file__).resolve().parent
os.chdir(root)
resources=['ui.html','boxes.json','direction.npz','B04.png','both.pt','bothrim.pt','mixed.pt',*[f'trial{v}.pt' for v in (14,15,16,17,19)]]
def command(args):
 subprocess.run(args,check=True,timeout=1800)
def build():
 if sys.platform!='win32' or sys.version_info[:2] not in ((3,12),(3,13)) or sysconfig.get_platform()!='win-amd64' or sysconfig.get_config_var('Py_GIL_DISABLED'):
  raise SystemExit('Windows x64 + Python 3.12 or 3.13 required')
 for f in resources:
  if not Path(f).is_file():raise FileNotFoundError(f)
 mode=sys.argv[1] if len(sys.argv)>1 else 'onefile'
 if mode not in ['onedir','onefile']:raise SystemExit('Use onedir or onefile')
 command([sys.executable,'app.py','--self-test'])
 args=[sys.executable,'-m','PyInstaller','--clean','--noconfirm','--noupx','--console','--name','PolySEM','--'+mode,'--copy-metadata','torch','--collect-all','skimage','--collect-data','scipy','--collect-data','sklearn']
 for f in resources:args+=['--add-data',f+';.']
 command(args+['app.py'])
 exe=root/('dist/PolySEM/PolySEM.exe' if mode=='onedir' else 'dist/PolySEM.exe')
 command([str(exe),'--self-test'])
 for file in ('说明.txt','补充说明.txt','B04.png','NOTICE.txt'):shutil.copy2(file,exe.parent)
 with open(exe,'rb') as h: digest=hashlib.file_digest(h,'sha256').hexdigest()
 exe.with_suffix('.exe.sha256').write_text(digest+'  PolySEM.exe\n')
 Path('dist/build-versions.txt').write_bytes(subprocess.check_output([sys.executable,'-m','pip','freeze']))
 print('PASS:',exe)
if __name__=='__main__':build()
