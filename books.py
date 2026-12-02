from pathlib import Path
from zipfile import ZipFile,ZipInfo
import subprocess,sys,json,hashlib
key=sys.argv[1]
entry=json.loads(Path('inputs.json').read_text())[key]
tag,name=entry['url'].split('/')[-2:]
repo='alextomov39-code/Kirei-Resource-Pack'
subprocess.run(['gh','release','download',tag,'-R',repo,'-p',name],check=True)
def digest(path,alg):
    with path.open('rb') as f:return hashlib.file_digest(f,alg).hexdigest()
src=Path(name);assert digest(src,'sha1')==key
target=src.rename('Kirei-Guide-'+key+'.zip')
with ZipFile(target,'a') as out,ZipFile('books.zip') as overlay:
    for n in overlay.namelist():
        if n.startswith('assets/'):
            assert n not in out.NameToInfo
            info=ZipInfo(n);info.create_system=0
            out.writestr(info,overlay.read(n))
assert digest(target,'sha1')==entry['expected']
subprocess.run(['gh','release','upload','kirei-class-books-20261201','-R',repo,str(target)],check=True)

