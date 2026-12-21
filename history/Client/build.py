from pathlib import Path
import shutil, zipfile, hashlib, json
root=Path(__file__).resolve().parent
source=root.parents[1]/"Volley-4.7/Spectator/Game"
ai=root.parent/"RBot-AA/multiplay/skirmish/RBot.js"
assert hashlib.sha256(ai.read_bytes()).hexdigest()=="dcb59675bd1d763b15f6bf2f4b7215ce2e4b6ab96635b7908f63db6edc6e64b7"
bot=ai.read_text(encoding="utf8").split("// Multiplayer banter.")[0]
game=root/"Game"
if not game.exists(): shutil.copytree(source,game)
shutil.copy2(source/"data/mp.wz",game/"data/mp.wz")
bot=bot[:bot.index("function eventDroidBuilt")]+bot[bot.index("const weaponList"):]
bot=bot.replace("let completed={};","")
for name in ["produce","maintain","fight"]:
 bot=bot.replace('setTimer("'+name+'"','setTimer("rbClient_'+name+'"')
js="""
var rbClientRun;
function rbClient_produce(){rbClientRun.produce();}
function rbClient_maintain(){rbClientRun.maintain();}
function rbClient_fight(){rbClientRun.fight();}
function rbClient_status(){rbClientRun.status();}
function rbClientStart(){
 dump("RBot shared mod",mapName,me,mapWidth,mapHeight,maxPlayers,playerData[me].name);
 if(!isMultiplayer || me!==1 || maxPlayers!==2 || mapWidth!==37 || mapHeight!==150 || mapName!=="RO_1v1Full_FIX" || !/^RBot(?:_\\d+)?$/.test(playerData[me].name))return;
"""+bot+"""
 function status(){
 const ds=enumDroid(me);
 const wall=enumStruct(me).filter(s=>s.y===wallY&&s.status===BUILT);
 dump("RBot",gameTime,"slot",me,"units",ds.length,"armed",ds.filter(guns).length,"wall",wall.length,"trucks",JSON.stringify(ds.filter(d=>d.droidType===DROID_CONSTRUCT).slice(0,2).map(d=>[d.id,d.x,d.y,d.order])));
 }
 rbClientRun={produce,maintain,fight,status};
 setTimer("rbClient_status",10000);
 status();
}
if(isMultiplayer && me===1)queue("rbClientStart",500);
"""
(root/"client.js").write_text(js,encoding="utf8")
with zipfile.ZipFile(root/"RBot-Duel.wz","w",zipfile.ZIP_DEFLATED) as z:
 z.writestr("multiplay/script/mods/init.js",js)
m=next((root/"Profile/maps").glob("2c-RO_1v1Full_FIX-549144b*.wz"))
assert hashlib.sha256(m.read_bytes()).hexdigest()==m.stem.split("-")[-1]
h=root/"LoopHost"
for p,name in [(h,"LocalTest"),(root/"LoopClient","RBot")]:
 mods=p/"mods/4.7.0/multiplay"
 mods.mkdir(parents=True,exist_ok=True)
 shutil.copy2(root/"RBot-Duel.wz",mods)
 (p/"maps").mkdir(exist_ok=True)
 shutil.copy2(m,p/"maps")
 (p/"config").write_text("[General]\nplayerName="+name+"\nlobbyserver=http://127.0.0.1:19999\nportMapping=0\nfullscreen=0\nwidth=1024\nheight=768\n")
(h/"autohost").mkdir(exist_ok=True)
(h/"multiplay/skirmish").mkdir(exist_ok=True,parents=True)
for f in ai.parent.glob("RBot.*"): shutil.copy2(f,h/"multiplay/skirmish")
cfg=json.loads((root.parent/"rbot3/Watch/autohost/test.json").read_text())
cfg["challenge"].pop("gamePassword")
cfg["challenge"]["name"]="RBot LAN test"
cfg["player_0"].update(ai="multiplay/skirmish/RBot.js",name="RBot")
cfg["player_1"]={"position":1,"team":1}
(h/"autohost/duel.json").write_text(json.dumps(cfg))
