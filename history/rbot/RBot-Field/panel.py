from pathlib import Path
import shutil,json
base=Path('../Headless47/lobby')
out=Path('local')
def change(file,*pairs):
 s=(base/file).read_text()
 for a,b in pairs:
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b)
 (out/file).write_text(s)
shutil.copytree(base/'panel',out/'panel',dirs_exist_ok=True)
change('panel_server.py',("pool.control(self.data['action'], self.data['key'])","pool.control(self.data['action'], self.data['key'], self.data.get('style','current'))"),
 ("or data.get('action') not in", "or data.get('style','current') not in ('current','aggressive')\n                    or data.get('action') not in"))
change('host.py',('def launch(port, events, key=\'opa\'):',"""def choose_script(home,style):
    if style not in ('current','aggressive'):
        raise ValueError('Unknown RBot style')
    dest=home/'multiplay/skirmish/rbot3.js'
    src=APP/('aggressive.js' if style=='aggressive' else 'rbot3.js')
    stage=dest.with_suffix('.next')
    shutil.copyfile(src,stage)
    stage.replace(dest)

def launch(port, events, key='opa', style='current'):"""),
 ("    humans = 1 if key", "    if key=='rbot':choose_script(home,style)\n    humans = 1 if key"),
 ('self.player = Player()',"""self.player = Player()
        self.style_file=ROOT/'rbot-style'
        self.style='aggressive' if self.style_file.exists() and self.style_file.read_text()=='aggressive' else 'current'"""),
 ('def control(self, action, key=None):',"""def control(self, action, key=None, style='current'):
        if style not in ('current','aggressive'):raise ValueError('Unknown style')"""),
 ('self.player.start(key)','self.player.start(key,style)'),
 ("        self.history.select(key, enabled)", """        if enabled and key=='rbot':
            if self.rooms and style!=self.style:raise BlockingIOError()
            tmp=self.style_file.with_suffix('.next')
            tmp.write_text(style)
            tmp.replace(self.style_file)
            self.style=style
        self.history.select(key, enabled)"""),
 ('player=self.player.snapshot(),','style=self.style, player=self.player.snapshot(),'),
 ('launch(port, self.events, self.key)','launch(port, self.events, self.key, self.style)'))
change('vps_player.py',('def start(self,game_id):',"""def start(self,game_id,style='current'):
        if style not in ('current','aggressive'):return False"""),
 ("cmd=[str(APP/'rbot-player')","binary=APP/('rbot-aggressive' if style=='aggressive' else 'rbot-player')\n            cmd=[str(binary)"),
 ("self.target=row['name']", "self.target=style.title()+' · '+row['name']"))
change('panel/index.html',('<h1>Lobby control</h1>', '''<h1>Lobby control</h1>
<section class="doctrine" aria-label="RBot play style">
<div><label for="style">RBot style</label><h2 id="styleName">Current</h2><p id="styleHelp"></p></div>
<select id="style"><option value="current">Current</option><option value="aggressive">Aggressive</option></select>
</section>'''))
css=out/'panel/style.css'
css.write_text(css.read_text()+"""
.doctrine{display:flex;align-items:center;justify-content:space-between;gap:16px;border-left:4px solid var(--green);margin-bottom:18px;padding:18px 22px}
.doctrine:has(option[value=aggressive]:checked){border-left-color:var(--amber)}
.doctrine h2{margin:3px 0}.doctrine p{margin:0;color:var(--muted);line-height:1.45}
.doctrine select{min-width:180px;width:auto;color:var(--light)}
@media(max-width:600px){.doctrine{display:block;padding:12px 16px}.doctrine select{margin-top:12px;width:100%}}
""")
change('panel/app.js',('function preview(){',"""function styleLabel(){return $('style').selectedOptions[0].textContent}
function showStyle(){
 $('styleName').textContent=styleLabel()
 $('styleHelp').textContent=$('style').value==='aggressive'?'Research cyborg armour and attack with a coordinated hover cannon wave.':'Hold the wall and build up twin assault cannons before pushing.'
 preview()
}
$('style').onchange=showStyle
function preview(){"""),
 ("'Slot 1 · RBot   /", "'Slot 1 · RBot ('+styleLabel()+')   /"),
 ("  $('host').disabled=", "  $('style').disabled=!online||!state||state.player.active||state.rooms.length>0||state.enabled\n  $('host').disabled="),
 ("  state=s;online=true","  if(s.enabled&&s.selected==='rbot')$('style').value=s.style\n  if(s.player.active&&s.player.target)$('style').value=s.player.target.startsWith('Aggressive')?'aggressive':'current'\n  if(!state||s.enabled||s.player.active)showStyle()\n  state=s;online=true"),
 ('pending={action:a,key,','pending={action:a,key,style:$(\'style\').value,'),
 ("refresh({action,key,version:", "refresh({action,key,style:$('style').value,version:"),
 ("'Join this game as RBot?", "'Join this game as RBot ('+styleLabel()+')?"))
# Standalone local preview, with the same rendering and no external network requests.
html=(out/'panel/index.html').read_text()
html=html.replace('<link rel="icon" href="/assets/favicon.png">','').replace('<link rel="stylesheet" href="/lobby/style.css"><script defer src="/lobby/app.js"></script>', '<style>'+css.read_text().replace('url(/assets/Oswald.ttf)','local("Arial")')+'</style>')
html=html.replace('<h1>Lobby control</h1>','<h1>Lobby control</h1><p>Local preview · Hosting and joining disabled</p>').replace('href="/bot"','href="#"')
js=(out/'panel/app.js').read_text().split('async function refresh(')[0]
js=js.replace("el('h3',r?","el('h3',r?")
html=html.replace('</body>',"""<script>"""+js+"""
maps="""+(out/'panel/maps.json').read_text()+"""
$('map').value='rbot'
$('map').onchange=preview
$('link').textContent='Local preview'
$('pilotStatus').textContent='Offline'
$('pilotNote').textContent='Your RBot style applies to hosted 1v1 games and joining as a player.'
showStyle()
new ResizeObserver(preview).observe($('terrain'))
</script></body>""")
(out/'Lobby-preview.html').write_text(html)
