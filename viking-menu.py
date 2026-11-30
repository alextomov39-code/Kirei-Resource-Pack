import hashlib,json,sys,zipfile,subprocess
from pathlib import Path
fmt=sys.argv[1]
pack=Path('Kirei-VikingMenu-format-'+fmt+'.zip')
sha=lambda p: hashlib.file_digest(p.open('rb'),'sha1').hexdigest()
assert sha(pack)==sys.argv[2]
font='assets/kireinative/font/detail_tiles.json'
atlas='assets/kireinative/textures/details/viking_skins_grid_0.png'
provider=json.loads(Path('viking-provider.json').read_text())
with zipfile.ZipFile(pack) as z:
    old={n:(z.getinfo(n).CRC,z.getinfo(n).file_size) for n in z.namelist()}
    data=json.loads(z.read(font))
    used={c for p in data['providers'] for row in p.get('chars',[]) for c in row}
    assert not (used & {c for p in provider for row in p['chars'] for c in row if c!='\0'})
    assert atlas not in old
data['providers'].extend(provider)
for n,b in [(font,json.dumps(data,ensure_ascii=False).encode()),(atlas,Path('viking_skins_grid_0.png').read_bytes())]:
    p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
subprocess.run(['zip','-q',str(pack),font,atlas],check=True)
with zipfile.ZipFile(pack) as z:
    assert set(z.namelist())==set(old)|{atlas}
    assert all((z.getinfo(n).CRC,z.getinfo(n).file_size)==v for n,v in old.items() if n!=font)
    assert z.testzip() is None and json.loads(z.read(font))==data
Path('viking-menu-'+fmt+'.sha1').write_text(sha(pack))
