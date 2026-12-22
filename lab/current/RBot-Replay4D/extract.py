import json, gzip, base64, pathlib
p=pathlib.Path.home()/'duel4d'
a=json.JSONDecoder().raw_decode((p/'play.log').read_text().split('__REPORTextended__')[-1])[0]
print([(q['usertype'],q['kills'],q['droidsLost']) for q in a['playerData']])
meta={};frames=[];index={}
for l in (p/'world.txt').open():
 v=l.split()
 if v[0]=='T':
  t=int(v[1]);row=[];frames.append(row);continue
 player,i,x,y,r,h,m,k,shot,target=map(int,v[1:11])
 if i not in index:index[i]=len(index)
 j=index[i]
 if j not in meta:meta[j]=[player,v[0]=='S',v[11],m,k,i]
 row.extend([j,x,y,r//256,h,target if shot>t-500 and shot else 0])
print(len(frames),len(meta))
raw=json.dumps([list(meta.values()),frames],separators=(',',':')).encode()
open('data.b64','wb').write(base64.b64encode(gzip.compress(raw,5)))
print(len(raw))
for i in range(0,len(frames),120):
 f=frames[i];print(i//2, sum(z!=0 for z in f[5::6]),[sum(meta[j][0]==k and not meta[j][1] for j in f[::6]) for k in (0,1)])
