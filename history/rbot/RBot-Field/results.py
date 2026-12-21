import re,json,glob
for f in sorted(glob.glob('*/*.log')):
 text=open(f).read()
 a=re.findall('__REPORTextended__(.+)',text)
 if not a:continue
 r=json.JSONDecoder().raw_decode(a[-1])[0]
 print(f,r['gameTime']//1000,[(x['ai']['scriptName'],x['usertype'],x['droidsBuilt'],x['droids'],x['kills']) for x in r['playerData'][:2]],text.count('Local AI loaded 1'),text.count('error   '),text.count('exited normally'))
