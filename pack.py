from pathlib import Path
import json,sys,zipfile,hashlib,subprocess,shutil
root=Path(__file__).resolve().parent
fmt=sys.argv[1]
route=json.loads((root/'inputs.json').read_text())[fmt]
filename=route['url'].split('/')[-1]
if len(sys.argv)>2:src=Path(sys.argv[2])
else:
 subprocess.run(['gh','release','download',route['url'].split('/')[-2],'-p',filename],check=True);src=Path(filename)
dst=Path(sys.argv[3]) if len(sys.argv)>3 else Path('Kirei-Firestorm-format-'+fmt+'.zip')
with src.open('rb') as f:assert hashlib.file_digest(f,'sha1').hexdigest()==route['sha1']
shutil.copyfile(src,dst)
data={f'assets/kireifirestorm/sounds/{n}.ogg':(root/(n+'.ogg')).read_bytes() for n in ('rumble','impact')}
data['assets/kireifirestorm/sounds.json']=b'{"rumble":{"sounds":["kireifirestorm:rumble"]},"impact":{"sounds":["kireifirestorm:impact"]}}'
with zipfile.ZipFile(dst,'a') as z:
 assert not data.keys() & set(z.namelist())
 for k,v in data.items():
  info=zipfile.ZipInfo(k);info.create_system=3;info.external_attr=0o644<<16;z.writestr(info,v)
with zipfile.ZipFile(dst) as z:assert all(z.read(k)==v for k,v in data.items())
