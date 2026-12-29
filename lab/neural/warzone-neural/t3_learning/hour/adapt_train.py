"""Train an adaptive ensemble from multiple matches, with game-level policy selection."""
from feedback import *
from export import export
def blend(names,sharpness):
    values=[metrics(label)['rank'] for label in names]
    w=np.exp((np.array(values)-max(values))*sharpness)
    w/=sum(w)
    vectors=[traits(label) for label in names]
    result={}
    for h in ['lab','tank','borg','drive','body']:
        mix=defaultdict(float)
        for weight,a in zip(w,vectors):
            for key in set(a['prior'][h])|set(a['bias'].get(h,{})):
                mix[key]+=float(weight)*(a['prior'][h].get(key,0)+a['bias'].get(h,{}).get(key,0))
        result[h]=dict(mix)
    return result,dict(zip(names,w.tolist()))
def run_iteration(labels,names):
    # Choose the initial distribution across the tested weapons using only outcomes.
    # The XP regressors and within-match residuals then alter that distribution per state.
    for i,name in enumerate(names):
        a=traits('online')
        a['prior'],a['mixture']=blend(['machine_gun','cannon','volley','arc','screen','formation'],[60,24][i])
        a.update(bias={},keep=9,settle=2,repair=-4,engage=4,reach=5,mass=.5,contact=-1,offset=-.45,inertia=-1.7)
        a['trust'].update(tank=.94,borg=.94,lab=.94)
        a['temp'].update(tank=.9,borg=.8,lab=.95)
        b=a['bandit']
        b.update(model=regress(labels,.45,450),transfer=[180,340][i],adapt=[145,220][i],
            study=[1.6,2][i],loss=.45,scale=220,shared=.33)
        a['trained']=labels
        export(name,a,controller='adaptive.js',parent='online')
if __name__=='__main__':
    labels=['online','explorer']
    for label in labels:
        assert len(rows(label))==5
        brief(label)
    run_iteration(labels,['blend1','blend2'])
