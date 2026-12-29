"""Gracefully switch 1v1 via the installed lobby service. Never kill an active game."""
import json, sys, time
import multiplayer as mp
import version_manager as vm

def request(body=None):
    cmd=('runuser -u caddy -- /usr/bin/curl -fsS --max-time 8 --unix-socket /run/opa-3v3/panel.sock ')
    if body is None:return json.loads(mp.ssh(cmd+'http://localhost/lobby/status').stdout)
    return json.loads(mp.ssh(cmd+"-H 'Origin: https://wz2100.uk' -H 'X-Lobby-Control: 1' "
                              "-H 'Content-Type: application/json' --data-binary @- http://localhost/lobby/control",
                              json.dumps(body).encode()).stdout)

def show(state):
    summary={k:state.get(k) for k in ('style','enabled','selected','botVersion','retry')}
    summary['rooms']=[(r['port'],r['phase'],r.get('botVersion'),r.get('registered')) for r in state['rooms']]
    print(summary,flush=True)

def switch(key):
    state=request()
    show(state)
    if state['selected']!='rbot':raise ValueError('Other map in use')
    if key:
        mp.sync()
        if key not in mp.state()['remote']['versions'] or not any(v['id']==key for v in state['versions']):
            raise ValueError('Upload missing or mismatched')
    if state['botVersion']==key and state['enabled']:return
    original=state['botVersion']
    style=state['style']
    if state['enabled']:
        state=request(dict(action='stop',key='rbot',style=style,version=state['version']))
        show(state)
    while state['rooms']:
        if state['enabled'] or state['botVersion']!=original:raise RuntimeError('Lobby changed by operator')
        time.sleep(12)
        state=request()
        show(state)
    if state['enabled'] or state['botVersion']!=original or state['selected']!='rbot' or state['style']!=style:
        raise RuntimeError('Lobby changed by operator')
    state=request(dict(action='host',key='rbot',style=style,botVersion=key,version=state['version']))
    show(state)
    if not state['enabled'] or state['botVersion']!=key:raise RuntimeError('Lobby selection failed')
    for _ in range(20):
        time.sleep(3)
        state=request()
        if any(r['registered'] and r['botVersion']==key for r in state['rooms']):
            show(state)
            print(mp.sync())
            return
    raise RuntimeError('Lobby registration not confirmed')

if __name__=='__main__':
    if len(sys.argv)==1:show(request())
    else:switch('' if sys.argv[1]=='--original' else sys.argv[1])
