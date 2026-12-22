exec(open('pie78.py').read().split('data=json')[0])
for k in json.load(open('names78.json')):
 d=stats('structure').get(k)
 if d:print(k,{a:b for a,b in d.items() if 'model' in a.lower() or 'weapon' in a.lower() or 'base' in a.lower()})
print([n for n in base.namelist() if 'tileset' in n][:16])
for f in (pathlib.Path.home()/'Downloads').glob('*1v1Full_FIX*.wz'):
 z=zipfile.ZipFile(f);print(z.namelist()[:15])
