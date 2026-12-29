"""Stage a new offline Linux tree. No network, installation or service changes."""
import argparse, gzip, hashlib, json, os, re, shutil, sys
from pathlib import Path
repo = Path(__file__).resolve().parents[1]
here = repo/'recovery'
def require(ok, msg):
    if not ok:
        raise ValueError(msg)
def digest(b):
    return hashlib.sha256(b).hexdigest()
def stage_public(root):
    import io, zipfile
    index = json.loads((here/'public-site.json').read_bytes())
    archive = b''.join(p.read_bytes() for p in sorted(here.glob('public-site.part*')))
    require(digest(archive)==index['sha256'], 'public archive')
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        require(sorted(z.namelist())==sorted(index['entries']), 'public site file list')
        for name,(sha,mode) in index['entries'].items():
            target = root/name
            require(target.resolve().is_relative_to(root) and not target.exists(), name)
            b = z.read(name)
            require(digest(b)==sha, name)
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(b)
            target.chmod(mode)
    print('Verified',len(index['entries']),'generated pages and artwork')
def stage(root):
    root = root.resolve()
    require(root != Path('/') and not root.exists(), 'Use a new staging directory')
    root.mkdir()
    files = json.loads((here/'files.json').read_bytes())
    for name,(sha,mode,packed) in files.items():
        target = root/name
        require(target.resolve().is_relative_to(root), name)
        if packed:
            data = gzip.decompress(b''.join(p.read_bytes() for p in sorted(here.glob(sha+'.part*'))))
        else:
            data = (repo/'server'/name).read_bytes()
        require(digest(data)==sha, name)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
        target.chmod(mode)
    stage_public(root)
    app = root/'opt/opa-3v3'
    player = root/'opt/rbot-player47'
    (player/'mode.lock').touch()
    for target in [app/'auto/engine',player/'rbot-aggressive',player/'rbot-player']:
        shutil.copy2(app/'original-repair-f411b078/engine',target)
    shutil.copy2(app/'aggressive.js',player/'rbot3.js')
    for release, names in [('original-d1f438ba',['aggressive.js']),('original-repair-f411b078',['original-repair.js']),('movement-0814bb73',['original-motion.js','movement-rbot.js','model-12.json'])]:
        for name in names:
            shutil.copy2(repo/'server/opt/opa-3v3'/release/name,app/release/name)
    state = 'motion-counter-e592af.json'
    lab = root/'var/lib/rblab'
    lab.mkdir(parents=True)
    shutil.copyfile(repo/'checkpoints'/state,lab/state)
    bits = json.loads((lab/state).read_bytes())['champ']
    release = app/'counter-e592af'
    src = (release/'controller.js').read_bytes()
    require(src in (release/'engine').read_bytes(),'engine/controller mismatch')
    prior = json.loads((release/'prior.json').read_bytes())
    inc = b'R"RB47('+src+b')RB47"'
    require(digest(inc)=='6d736c54017b28ecaad4b2d0f607e28d8cc89ef839c37fadd41df12b539be0dd','source mismatch')
    (root/'rbot-controller.inc').write_bytes(inc)
    patch = (repo/'engine/current/player.patch').read_text()
    offsets = re.search(r'size_t offsets\[\] = \{([\d,]+)\}',patch)[1].split(',')
    require(len(offsets)==len(prior['keys'])==len(prior['bits'])==27 and re.fullmatch('[01]{27}',bits),'movement policy')
    for k,v,pos in zip(prior['keys'],prior['bits'],offsets):
        token=('"'+k+'": '+v).encode()
        require(src.count(token)==1 and src.index(token)+len(token)-1==int(pos),k)
    gate = app/'gatehold-810e8d3a'
    fixed = (gate/'controller.js').read_bytes().replace(b'\r\n',b'\n')
    require(fixed in (gate/'engine').read_bytes(),'GateHold controller mismatch')
    include = b'R"RB47('+fixed+b')RB47"\n'
    require(digest(include)=='da3ddde350e439ae99327b4eea8b210b5c15e444900126bb7c724461dfa086b3','GateHold include mismatch')
    (root/'gatehold-controller.inc').write_bytes(include)
    site = root/'srv/wz2100/public'
    icons = set(re.findall(r'art-[a-z0-9]+\.webp',(site/'bot/v5/six/catalog.json').read_text()))
    require(icons and all((site/'assets/library/tech'/p).is_file() for p in icons),'missing icons')
    for page in ['index.html','watch.html']:
        for path in re.findall(r'(?:href|src)="(/(?:bot/|assets/)[^"?]+)',(site/'bot'/page).read_text(encoding='utf8')):
            require((site/path[1:]).is_file(),path)
    for p in app.rglob('*.py'):
        compile(p.read_bytes(),str(p),'exec')
    print('Verified',len(files),'manifest entries,',len(icons),'research images, 27 policy offsets and embedded controller')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    stage(parser.parse_args().destination)
