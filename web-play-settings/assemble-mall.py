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
if payload.is_file():
    base=(directory/"mall-4619852.pck").read_bytes()
    delta=json.loads(gzip.decompress(payload.read_bytes()))
    assert sha256(base).hexdigest()==delta["base"], "Unexpected base pack"
    result=b"".join(base[part[0]:part[0]+part[1]] if isinstance(part,list) else b64decode(part,validate=True) for part in delta["ops"])
    assert len(result)==delta["size"]==settings["fileSizes"][pack]
    assert sha256(result).hexdigest()==delta["sha"], "Pack hash mismatch"
    (directory/pack).write_bytes(result)
    payload.unlink()
