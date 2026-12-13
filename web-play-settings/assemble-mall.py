"""Assemble only the verified, compiled Zombie World web export from its published base."""
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import gzip
import json
import re
import sys

directory=Path(sys.argv[1])
html=(directory/"index.html").read_text()
settings=json.loads(re.search(r"const GODOT_CONFIG = (\{[^\n]+\});",html)[1])
pack=settings["mainPack"]
assert re.fullmatch(r"mall-[a-f0-9]{7}\.pck",pack)
payload=directory/f"mall-delta-{pack[5:-4]}.bin"
parts=sorted(directory.glob(payload.name+".[0-9][0-9]"))
if parts:
    assert [p.name for p in parts]==[f"{payload.name}.{i:02}" for i in range(len(parts))], "Missing game pack chunk"
if payload.is_file() or parts:
    base=(directory/"mall-4619852.pck").read_bytes()
    packed=payload.read_bytes() if payload.is_file() else b"".join(p.read_bytes() for p in parts)
    delta=json.loads(gzip.decompress(packed))
    assert sha256(base).hexdigest()==delta["base"], "Unexpected base pack"
    result=b"".join(base[part[0]:part[0]+part[1]] if isinstance(part,list) else b64decode(part,validate=True) for part in delta["ops"])
    assert len(result)==delta["size"]==settings["fileSizes"][pack]
    assert sha256(result).hexdigest()==delta["sha"], "Pack hash mismatch"
    (directory/pack).write_bytes(result)
    if payload.is_file(): payload.unlink()
    for part in parts: part.unlink()
