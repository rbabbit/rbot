from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix,balanced_accuracy_score
import json,numpy as np
def load(ids):
 a=np.vstack([np.fromfile(f'samples/{i}.bin',np.float32).reshape(-1,17) for i in ids])
 return a[:,:-1],a[:,-1].astype(int)
x,y=load(range(8))
clf=RandomForestClassifier(n_estimators=17,max_depth=11,min_samples_leaf=80,random_state=71,n_jobs=4,max_samples=.55)
clf.fit(x,y)
print('train',len(y),np.bincount(y))
forest=[]
for tree in clf.estimators_:
 t=tree.tree_
 nodes=[]
 for i,feat in enumerate(t.feature):
  if feat<0:
   v=t.value[i,0];nodes.append([int(a) for a in np.rint(10000*v/v.sum())])
  else:nodes.append([int(feat),float(t.threshold[i]),int(t.children_left[i]),int(t.children_right[i]),0])
 forest.append(nodes)
Path('forest.json').write_text(json.dumps(forest,separators=(',',':')))
for ids in [[8],[9],[8,9]]:
 a,b=load(ids);pred=clf.predict(a)
 print(ids,len(b),np.mean(pred==b),np.mean(np.bincount(y).argmax()==b),balanced_accuracy_score(b,pred))
 if len(ids)>1:
  print(confusion_matrix(b,pred))
  Path('samples/test.json').write_text(json.dumps([a[::53].tolist(),pred[::53].tolist()]))
