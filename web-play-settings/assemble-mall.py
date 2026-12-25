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
def reconstruct(name, base, expected_size=None):
    payload=directory/f"mall-delta-{name[5:-4]}.bin"
    parts=sorted(directory.glob(payload.name+".[0-9][0-9]"))
    if parts:
        assert [p.name for p in parts]==[f"{payload.name}.{i:02}" for i in range(len(parts))], "Missing game pack chunk"
    assert payload.is_file() or parts, "Compiled game delta missing"
    packed=payload.read_bytes() if payload.is_file() else b"".join(p.read_bytes() for p in parts)
    delta=json.loads(gzip.decompress(packed))
    assert sha256(base).hexdigest()==delta["base"], "Unexpected base pack"
    result=b"".join(base[part[0]:part[0]+part[1]] if isinstance(part,list) else b64decode(part,validate=True) for part in delta["ops"])
    assert len(result)==delta["size"]
    if expected_size is not None:
        assert len(result)==expected_size
    assert sha256(result).hexdigest()==delta["sha"], "Pack hash mismatch"
    (directory/name).write_bytes(result)
    if payload.is_file(): payload.unlink()
    for part in parts: part.unlink()
    return result

original=(directory/"mall-4619852.pck").read_bytes()
previous=reconstruct("mall-cec7d0a.pck",original,18336200)
assert sha256(previous).hexdigest()=="be0a0fb950269f72bfa96a715da4e68eb5118452d307c523b3112f98e6de6dac"
greetings=reconstruct("mall-eed9429.pck",previous,18752712)
assert sha256(greetings).hexdigest()=="4a29bd6c0abd3aec3b8b4ffceb65f6f8fb5b7ac7fc0882287647f208d46dbbf1"
story=reconstruct("mall-c8c7db6.pck",greetings,25429196)
assert sha256(story).hexdigest()=="26209f94ff5a2fa720b7d75442a020427a273cecb13373af4814af69982ebd25"
cast_base=reconstruct("mall-6ad565c.pck",story,25428684)
assert sha256(cast_base).hexdigest()=="b6a8a35a9982d495f7ef3c8e5d45eb1434d8b0c3866ce41d26215ca80e0e83cc"
cast=reconstruct("mall-7432329.pck",cast_base,25156044)
assert sha256(cast).hexdigest()=="346ec4ebd907ca14329ba664ab6fc96f969193dfd0fe186e17496536c254e7b0"
narration=reconstruct("mall-78de85c.pck",cast,25637212)
assert sha256(narration).hexdigest()=="4f3368eb5993aa7901db8fe4f8297ff8cfe449ebc0093fb062f6f83da7186b95"
formal_previous=reconstruct("mall-9b1a97d.pck",narration,28721080)
assert sha256(formal_previous).hexdigest()=="e02f171ff90aa0ac84315afd6b35f4ecb412ba6124c8811ac91856af845385ee"
assert pack in ("mall-915ccda.pck", "mall-eec3640.pck", "mall-001a038.pck", "mall-79db1ef.pck", "mall-a8eba78.pck", "mall-6430ca4.pck", "mall-4eb718d.pck", "mall-dc07590.pck", "mall-c433c8d.pck")
release_access=reconstruct("mall-8ee8abb.pck",original,36432512)
assert sha256(release_access).hexdigest()=="8208ce99d1ac3907dd8f8e2a753868b53db0893a9368d2f89dfa28a1e10a7acb"
mall_roster=reconstruct("mall-6003592.pck",release_access,26454152)
assert sha256(mall_roster).hexdigest()=="0185fbc9d82fe642826d0b500f936d2c6dc7cbecd77550bcab5c5508460d3e2b"
device_patch=reconstruct("mall-f3400c5.pck",mall_roster,26541896)
assert sha256(device_patch).hexdigest()=="b35b21f591b0835b287e53bc6e5af30632e24bac50d0d6f3328d00a97ee83f57"
result=reconstruct("mall-915ccda.pck",device_patch,26542232)
assert sha256(result).hexdigest()=="b57b8219d649cb6e48a5941a6c1565e8a2c1244e3a48616dd5395dbb5046c536"
if pack in ("mall-eec3640.pck", "mall-001a038.pck", "mall-79db1ef.pck", "mall-a8eba78.pck", "mall-6430ca4.pck", "mall-4eb718d.pck", "mall-dc07590.pck", "mall-c433c8d.pck"):
    previous_pack="mall-eec3640.pck"
    payload=directory/f"{previous_pack}.delta.gz"
    cfg=json.loads(gzip.decompress(payload.read_bytes()))
    sources=(result,formal_previous)
    assert cfg["bases"] == [sha256(src).hexdigest() for src in sources]
    result=b"".join(sources[p[0]][p[1]:p[1]+p[2]] if isinstance(p,list) else b64decode(p,validate=True) for p in cfg["ops"])
    assert len(result)==cfg["size"]==36616472
    assert sha256(result).hexdigest()==cfg["sha"]=="bb9c912a00e9d7151885d231805ac699ae0dbc69759b90a0f96265b51c9f53f4"
    (directory/previous_pack).write_bytes(result)
    payload.unlink()
    if pack!=previous_pack:
        result=reconstruct("mall-001a038.pck",result,37450676)
        assert sha256(result).hexdigest()=="e3b590eac056e5c885bf6fe27fbbead1052fd4a6d90388e626d7638415cbb8a7"
if pack in ("mall-79db1ef.pck", "mall-a8eba78.pck", "mall-6430ca4.pck", "mall-4eb718d.pck", "mall-dc07590.pck", "mall-c433c8d.pck"):
    result=reconstruct("mall-79db1ef.pck",result,38218404)
    assert sha256(result).hexdigest()=="800b533cfef8e4fefe81e5e4bd7c7e00b3c519197537b3fc3fc21b231211a0c1"
if pack in ("mall-a8eba78.pck", "mall-6430ca4.pck", "mall-4eb718d.pck", "mall-dc07590.pck", "mall-c433c8d.pck"):
    base_pack = "mall-a8eba78.pck"
    chunks = [directory / f"{base_pack}.{index}" for index in range(4)]
    result = b"".join(chunk.read_bytes() for chunk in chunks)
    if pack == base_pack:
        assert len(result) == settings["fileSizes"][pack]
    assert len(result) == 41780040
    assert sha256(result).hexdigest() == "6ab20f717222c3d58f281e45847900d19c41aec8f17707912e63b4805bf4dfdb"
    (directory / base_pack).write_bytes(result)
    for chunk in chunks:
        chunk.unlink()
if pack in ("mall-6430ca4.pck", "mall-4eb718d.pck", "mall-dc07590.pck", "mall-c433c8d.pck"):
    result = reconstruct("mall-6430ca4.pck", result, 47165728)
    assert sha256(result).hexdigest() == "2336162fdc8f7673de3c30abb1af0d7a7e5e302bd0c97bf4878ff0292f3cdfda"
if pack in ("mall-4eb718d.pck", "mall-dc07590.pck", "mall-c433c8d.pck"):
    result = reconstruct("mall-4eb718d.pck", result, 47165792)
    assert sha256(result).hexdigest() == "4f57a99889428415d322acf108d50d4c5a802487917854f1f29d83da02fd4361"
if pack in ("mall-dc07590.pck", "mall-c433c8d.pck"):
    result = reconstruct("mall-dc07590.pck", result, 47166592)
    assert sha256(result).hexdigest() == "e7783a8556c46635cf3a9975cd8e7b280488fd048be4a425e1fc91d9c42a2722"
if pack == "mall-c433c8d.pck":
    result = reconstruct(pack, result, settings["fileSizes"][pack])
    assert sha256(result).hexdigest() == "b725ac21191db8c0afa463d0858962e8d9481bf81c2c6412468436569a7142d2"
(directory/"mall-c8c7db6.pck").unlink()


# Deploy the separate Farm School web build with the same released Godot runtime.
from shutil import copyfile

farm_source = Path("farm-school")
farm = directory.parent / "farm-school"
farm.mkdir(exist_ok=True)
farm_html = (farm_source / "index.html").read_text()
farm_config = json.loads(re.search(r"const GODOT_CONFIG = (\{[^\n]+\});", farm_html)[1])
assert re.search(r'name="game-commit" content="[a-f0-9]{40}"', farm_html)
farm_pack = farm_source / "index.pck"
farm_asset = farm_config["mainPack"]
assert re.fullmatch(r"farm-[a-f0-9]{7}\.pck", farm_asset)
assert ('content="' + farm_asset[5:-4]) in farm_html
farm_base = farm_pack.read_bytes()
assert sha256(farm_base).hexdigest() == "bf4f0eab2cf0a20f67ef391e1153686293dca2af5ab04bdb688f9f166f7cded3"
def build_farm(asset, baseline):
    payload = farm_source / f"{asset}.delta.gz"
    parts = sorted(farm_source.glob(payload.name+".[0-9][0-9]"))
    if parts:
        assert [p.name for p in parts] == [f"{payload.name}.{i:02}" for i in range(len(parts))], "Missing Farm pack chunk"
    raw = payload.read_bytes() if payload.is_file() else b"".join(p.read_bytes() for p in parts)
    delta = json.loads(gzip.decompress(raw))
    assert delta["base"] == sha256(baseline).hexdigest()
    data = b"".join(baseline[part[0]:part[0]+part[1]] if isinstance(part,list)
                    else b64decode(part,validate=True) for part in delta["ops"])
    assert len(data) == delta["size"]
    assert sha256(data).hexdigest() == delta["sha"]
    return data
farm_previous = build_farm("farm-6d2c6ee.pck", farm_base)
assert sha256(farm_previous).hexdigest() == "020ee509114cb5482e1c13cf78f2d29e37ff634743d1fb83f59a76614e8088ed"
farm_ac = build_farm("farm-ac5aae5.pck", farm_previous)
assert sha256(farm_ac).hexdigest() == "4e2e026f42bd807b0d639bdb913232b1b1fac02f00dc79af8e248dad3a539769"
(farm / "farm-ac5aae5.pck").write_bytes(farm_ac)
farm_public_previous = build_farm("farm-2191754.pck", farm_ac)
assert sha256(farm_public_previous).hexdigest() == "ba19b7d5eb483d7df2910c7226993cfee4681f793131e135fd7614e4321c995f"
(farm / "farm-2191754.pck").write_bytes(farm_public_previous)
farm_controller = build_farm("farm-06f98cc.pck", farm_public_previous)
assert sha256(farm_controller).hexdigest() == "250a26e5daed2ae1e7b15679a13897e63cdd5a0b5f36d41249cee60704be40e5"
(farm / "farm-06f98cc.pck").write_bytes(farm_controller)
farm_4lang = build_farm("farm-1c794e6.pck", farm_controller)
assert sha256(farm_4lang).hexdigest() == "881454ffe7189fe52d81cd2ada3c496f53fb6e14e6200c913f82f5b2faa00d48"
(farm / "farm-1c794e6.pck").write_bytes(farm_4lang)
farm_dorm = build_farm("farm-1417331.pck", farm_4lang)
assert sha256(farm_dorm).hexdigest() == "5da860ca9bc2b5d4a33a2ac50d22d1cc4783daa729a4a46a3196b1fa407b7a3e"
(farm / "farm-1417331.pck").write_bytes(farm_dorm)
farm_bgm = (farm_source / "farm-f21260b.pck").read_bytes()
assert sha256(farm_bgm).hexdigest() == "ead7ef27c9556ff7ebe58684094e9de0b5c639a6f77d62db5be3bf12b9875b4a"
(farm / "farm-f21260b.pck").write_bytes(farm_bgm)
farm_audio_release = build_farm("farm-f574eb5.pck", farm_bgm)
assert sha256(farm_audio_release).hexdigest() == "09252380769b9c7ea553b1d12e15b2dbdb530fa6149df0da3707a94efbd912b7"
(farm / "farm-f574eb5.pck").write_bytes(farm_audio_release)
farm_dub = build_farm("farm-f73b3b4.pck", farm_audio_release)
assert sha256(farm_dub).hexdigest() == "5fc7a99553462e50ca934e8e6ccddb4ed1b276b119f6b0ca33b6d1c5f55256f1"
(farm / "farm-f73b3b4.pck").write_bytes(farm_dub)
assert farm_asset == "farm-634bef3.pck"
farm_result = build_farm(farm_asset, farm_dub)
assert len(farm_result) == farm_config["fileSizes"][farm_asset]
assert sha256(farm_result).hexdigest() == "5d769aa66a81386de403ea12b037545c9b97ba2647680a0428d0f87ea4ebb9e9"
(farm / "farm-6d2c6ee.pck").write_bytes(farm_previous)
copyfile(farm_source / "index.html", farm / "index.html")
(farm / "farm-062cb3e.pck").write_bytes(farm_base)
(farm / "index.pck").write_bytes(farm_result)
(farm / farm_asset).write_bytes(farm_result)
for name in (
    "engine-compressed.bin", "fflate.js", "unpack.js", "index.js", "index.png",
    "index.audio.worklet.js", "index.audio.position.worklet.js",
    "Godot-COPYRIGHT.txt", "Godot-LICENSE.txt", "Noto-OFL.txt", "fflate-LICENSE.txt",
):
    copyfile(directory / name, farm / name)
assert "./farm-school/" in (directory.parent / "index.html").read_text()