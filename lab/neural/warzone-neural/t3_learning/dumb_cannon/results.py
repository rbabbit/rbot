"""Small standalone results page built entirely from verified records."""
from pathlib import Path
import json,collections,numpy as np
ROOT=Path(__file__).resolve().parents[3]/'t3-bot/cannon25'

def page():
    full=json.loads((ROOT/'details.json').read_text())
    groups=json.loads((ROOT/'summary.json').read_text())
    rows=[r for r in full if r['group']=='updated']
    base=[r for r in full if r['group']=='original']
    delta=100*(groups['updated']['ratio']/groups['original']['ratio']-1)
    def seconds(n):
        return f'{round(n)//60}m {round(n)%60:02d}s'
    def draw(g):
        pairs=np.array([(a['kills'],a['lost']) for a in g])
        counts=pairs[rng.integers(0,len(g),size=(20000,len(g)))].sum(1)
        return counts[:,0]/counts[:,1]
    rng=np.random.default_rng(25)
    lower,upper=np.quantile(100*(draw(rows)/draw(base)-1),[.025,.975])
    changes=lambda key:sum((collections.Counter(r[key]) for r in rows),collections.Counter())
    changed=changes('changed_from_native')
    scored=changes('changed_by_forecast')
    completed=changes('completed_changes')
    forecasts=changes('forecast_counts')
    out=['# Dumbot Cannon versus BFC','',
        'Warzone 2100 4.7.0, RO_1v1Full_FIX, T1 full bases. Dumbot played from slot zero throughout. BFC was the only opponent.',
        '','| Group | Wins | Losses | Time limits | Enemy units killed | Own units lost | Kill / loss | Enemy buildings destroyed | Mean game time |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for key,g in groups.items():
        out.append(f"| {key.capitalize()} | {g['wins']} | {g['losses']} | {g['limit']} | {g['kills']} | {g['lost']} | {g['ratio']:.3f} | {g['buildings_destroyed']} | {seconds(g['mean_seconds'])} |")
    out.extend(['',f'The updated kill-to-loss ratio changed by {delta:+.1f}% from original Cannon. A descriptive 95% bootstrap interval for that change is {lower:+.1f}% to {upper:+.1f}%. This resamples the two groups of ten matches independently with replacement 20,000 times. These are small samples from one fixture. The five exploration matches are excluded from this comparison.',
        '', '## What the updated bot chose', '',
        '| Choice | Forecasts | Different from native recommendation | Different from learned prior after forecasting | Changed and completed |',
        '|---|---:|---:|---:|---:|'])
    for h,label in [('plan','Attack or defend'),('lab','Research'),('tank','Vehicle'),('borg','Cyborg')]:
        out.append(f"| {label} | {forecasts[h]} | {changed[h]} | {scored[h]} | {completed[h] if h!='plan' else 'Group preference'} |")
    out+=['',f"The game logs show {groups['updated']['checks']:,} predictions with subsequent observations. Differences are measured against the native recommendation in the same game state. The prior includes a learned preference and a bonus for keeping the original choice. The two difference columns can overlap. A completed change requires a matching research or unit completion event. Plans select a group mode and leave individual orders to Dumbot.",
        '', '## All 25 matches','', '| No. | Group | Result | Duration | Enemy kills by Dumbot | Own units lost | Enemy buildings destroyed | Replay reference |',
        '|---:|---|---|---:|---:|---:|---:|---|']
    for i,r in enumerate(full,1):
        result={-1:'Loss',0:'Time limit',1:'Win'}[r['result']]
        out.append(f"| {i} | {r['group']} | {result} | {seconds(r['seconds'])} | {r['kills']} | {r['lost']} | {r['buildings_destroyed']} | {r['job'][9:17]} |")
    out+=['','The group names match the replay folders in the archive. The original and learned packages use the same script name and are intended for separate fixture runs. The learned bot was tested as a separate candidate only.']
    (ROOT/'results.md').write_text('\n'.join(out)+'\n',encoding='utf8')
    print('\n'.join(out[4:19]))
if __name__=='__main__':page()