"""Append the Boomeraxe model to one verified production resource pack."""
import copy, hashlib, json, sys, zipfile
from pathlib import Path

def compact(data):
    return json.dumps(data,ensure_ascii=False,separators=(",",":")).encode()

def build(base,output,fmt,model,expected):
    with base.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha1").hexdigest()==expected
    with zipfile.ZipFile(base) as src:
        old=set(src.namelist())
        additions={"assets/kirei/models/item/boomeraxe.json":(model/"boomeraxe.json").read_bytes(),
                   "assets/kirei/textures/item/boomeraxe.png":(model/"boomeraxe.png").read_bytes(),
                   "credits/boomeraxe.txt":b"Battle axe by Alpha_marinade\nhttps://sketchfab.com/3d-models/battle-axe-4e5180c50a7640d4b8f7a74d1abbcf25\nAdapted for Kirei Viking.\n"}
        assert not old.intersection(additions)
        key="warped_fungus_on_a_stick"
        path="assets/minecraft/"+("models/item/" if fmt<46 else "items/")+key+".json"
        for name in {path}|{n for n in old if n.endswith("/"+path)}:
            if fmt<46:
                data=json.loads(src.read(name)) if name in old else {"parent":"minecraft:item/handheld_rod","textures":{"layer0":"minecraft:item/"+key}}
                rules=data.setdefault("overrides",[])
                assert not any(r.get("predicate",{}).get("custom_model_data",0)>=623041 for r in rules)
                fallback="kirei:item/boomeraxe_default"
                additions["assets/kirei/models/item/boomeraxe_default.json"]=compact({k:v for k,v in data.items() if k!="overrides"})
                rules.extend([{"predicate":{"custom_model_data":623041},"model":"kirei:item/boomeraxe"},{"predicate":{"custom_model_data":623042},"model":fallback}])
            else:
                data=json.loads(src.read(name)) if name in old else {"model":{"type":"minecraft:model","model":"minecraft:item/"+key}}
                original=data["model"]
                data["model"]={"type":"minecraft:range_dispatch","property":"minecraft:custom_model_data","index":0,
                    "fallback":original,"entries":[{"threshold":623041,"model":{"type":"minecraft:model","model":"kirei:item/boomeraxe"}},{"threshold":623042,"model":original}]}
            additions[name]=compact(data)
        with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
            for info in src.infolist():
                dst.writestr(copy.copy(info),additions.pop(info.filename) if info.filename in additions else src.read(info))
            for n,b in additions.items():dst.writestr(n,b)
        with zipfile.ZipFile(output) as dst:
            assert dst.testzip() is None
            for i in src.infolist():
                if i.filename==path or i.filename.endswith("/"+path):continue
                assert dst.getinfo(i.filename).CRC==i.CRC and dst.getinfo(i.filename).file_size==i.file_size
    with output.open("rb") as stream:return hashlib.file_digest(stream,"sha1").hexdigest()
if __name__=="__main__":
    fmt=int(sys.argv[1]);r=json.loads(Path("boomeraxe-inputs.json").read_text())[str(fmt)]
    out=Path(f"Kirei-Boomeraxe-format-{fmt}.zip")
    digest=build(Path("base.zip"),out,fmt,Path("boomeraxe-model"),r["sha1"])
    Path(f"boomeraxe-hash-{fmt}.txt").write_text(digest)
