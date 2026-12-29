"""The first match belongs to the original build. Lock a second build for 2-10."""
from crown_run import *
import crown_run as base
SERIES=ROOT/'generation2-cannon-bastion'
PACKAGE=SERIES/'T3-Cannon-Bastion.wz'
def candidate():
    assert sha(BOT)==read(CROWN/'lock.json')['candidate']==read(CROWN/'game01/native.json')['bot']
    with zipfile.ZipFile(BOT) as z:src=z.read(JS).decode()
    def change(a,b):
        nonlocal src
        src=edit(src,a,b)
    # Begin walking as constructors roll off the production line. Keep the muster
    # and all 29 finished cells as the hard gate for every armed factory.
    change('if(crew.mustered&&trucks.length){','if(trucks.length&&(crew.mustered||trucks.length+crew.queued.size>=crew.cap)){')
    change('crew.line=line.sort((a,b)=>Math.abs(a.x-18)-Math.abs(b.x-18));',
       '''// Schedule the nine longest builds first. Send the next six to the gates.
 const work=k=>k===engGun?0:k===engGate?1:2;
 crew.line=line.sort((a,b)=>work(a.key)-work(b.key)||Math.abs(b.x-18)-Math.abs(a.x-18));''')
    change('if(crew.service.size<4){','if(crew.service.size<4&&crew.mustered&&(!crew.line.length||crew.line.every(p=>crew.jobs.size&&Array.from(crew.jobs.values()).some(q=>engAt(q,p))||all.some(q=>engAt(p,q)))||isStructureAvailable(engShop,me))){')
    change('if(crew.service.size!==prior)g2emit','if(crew.service.size>=4&&crew.service.size!==prior)g2emit')
    change('(ready&&trucks.length>=crew.cap)', '(ready&&crew.mustered&&trucks.length>=crew.cap)')
    change('const broken=crew.line.length&&gameTime>150000','const broken=crew.mustered&&crew.line.length&&gameTime>150000')
    # Restore safe sectors when the shells are falling on a different wing.
    change('const withdrawal=Array.from(crew.alerts.values()).some(a=>a.role!=="truck");',
       'const withdrawal=Array.from(crew.alerts.values()).some(a=>a.role!=="truck"&&a.until-gameTime>=8500);')
    change('if(backline.length>=24&&!aa)return;', '''const ongoing=Array.from(crew.jobs.values()).filter(j=>j.op==="field").length;
 if(!aa&&(ongoing>=4||backline.length+ongoing>=(countDroid(DROID_ANY,me)<110?10:20)))return;''')
    change('if(!crew.released||!free.length||gameTime<nextSite||playerPower(me)-queuedPower(me)<260)return;',
        'if(!crew.released||!free.length||gameTime<nextSite||playerPower(me)-queuedPower(me)<750)return;')
    # Match the opponent's cyborg pressure. Keep capacity for tanks and retain
    # the contact-selected mix as the floor once both lines have met.
    change('let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;',
      '''let screen=forces.filter(d=>d.droidType===DROID_CYBORG).length;
 const assault=enumDroid(1-me,DROID_CYBORG).length;
 const screenGoal=Math.max(chosen?[10,38,78][mix]:17,Math.min(54,Math.ceil(assault*.86)+12));
 const rush=assault>screen&&forces.length<105;''')
    change('&&screen<[10,38,78][mix]', '&&screen<screenGoal')
    change('if(funds<160||screen>=(chosen?[10,38,78][mix]:17)||forces.length>140)break;',
      'if(funds<(rush?65:130)||screen>=screenGoal||forces.length>140)break;')
    change('funds-=230;lineCount++;','funds-=gun===medium[2]?125:205;lineCount++;')
    change('funds-=120;screen++;','funds-=w.includes("Hvywpn")?120:75;screen++;')
    change('const gun=weapons(specialist).find(available);',
      '''// Keep a cheap reserve against large waves until HPV is available.
  const gun=rush&&!hpv&&available(medium[2])?medium[2]:weapons(specialist).find(available);''')
    change('const queue=hpv&&lab.id===labs[0].id?[...rail,...goals]:goals;',
       '''const core=["R-Struc-Research-Upgrade07","R-Wpn-Cannon-Damage07","R-Wpn-Cannon-Accuracy02"];
  const queue=hpv&&lab.id===labs[0].id?[...rail,...goals]:
     hpv?[...core,...goals]:goals;''')
    # The old guard returned before checking readiness and could freeze the whole
    # army behind the line while the other side replaced losses.
    change('if((!W.length||W[14]>0)&&!released', '''const healthy=army.filter(d=>d.health>65);
 const upgraded=healthy.filter(d=>d.droidType===DROID_WEAPON&&!medium.slice(1).includes(d.weapons[0].id));
 const closeForce=enemies.filter(e=>e.type===DROID&&(e.y-wallY)*uy<14);
 const heavyScreen=healthy.filter(d=>d.body==="CyborgHeavyBody").length;
 if(!released&&!inside&&chosen&&healthy.length>closeForce.length*1.12&&
   ((upgraded.length>=52&&healthy.length>=91)||(heavyScreen>=15&&upgraded.length>=36)||
    (healthy.length>=112&&upgraded.length>=26&&closeForce.length<42))){
   released=true;debug("COUNTER "+gameTime+" "+healthy.length+" "+upgraded.length+" "+closeForce.length);
 }
 if((!W.length||W[14]>0)&&!released''')
    change('if(!dispatched&&pressure.length>=12&&army.length>=(posture===2?40:65)){',
       'if(!dispatched&&pressure.length>=12&&army.length>=Math.max(65,pressure.length+24)){')
    change('Math.floor(army.length*(posture===2 ? .65:.41))','Math.min(army.length-pressure.length-14,Math.floor(army.length*(posture===2 ? .55:.41)))')
    change('if(close&&distance(d,close)<6&&front(close)<1)g2order(orderDroidObj,d,DORDER_ATTACK,close);',
       '''const reach=Stats.Weapon[d.weapons[0].fullname].MaxRange/128;
  if(close&&distance(d,close)<=reach-.20)g2order(orderDroidObj,d,DORDER_ATTACK,close);''')
    change('const cap=pushing?Math.min(repair,Math.floor(ground.length*.06)):2*repair;',
       'const cap=pushing?Math.min(repair,Math.floor(ground.length*.06)):Math.min(3*repair,Math.ceil(ground.length*.30));')
    change('d.health<(rush?20:g2Low===2?45:34)','d.health<(rush?30:pushing?(g2Low===2?34:29):g2Low===2?67:53)')
    change('if(!rush&&g2Low===2&&d.health>=34)g2Overrides++;','if(!rush&&g2Low===2&&d.health>=(pushing?29:53))g2Overrides++;')
    return src

def generate():
    check()
    assert not list(SERIES.glob('game*/launch.json'))
    SERIES.mkdir(exist_ok=True)
    src=candidate()
    assert coverage(src)==read(CROWN/'capabilities.json')
    path=SERIES/'rbot3.js'
    path.write_text(src,encoding='utf8',newline='\n')
    subprocess.run(['node','--check',str(path)],check=True)
    with zipfile.ZipFile(PACKAGE,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(JS,src)
        z.writestr('multiplay/skirmish/rbot3.json',json.dumps({'AI':{'name':'T3 Cannon Bastion','js':'rbot3.js'}}))
    lock=dict(read(CROWN/'lock.json'),candidate=sha(PACKAGE),parent=sha(BOT),script=sha(path))
    save(SERIES/'lock.json',lock)
    print(lock)
if __name__=='__main__':
    if sys.argv[1]=='build':generate()
    elif sys.argv[1]=='games':
        with zipfile.ZipFile(PACKAGE) as z:assert z.read(JS)==candidate().encode()
        base.CROWN=SERIES
        base.BOT=PACKAGE
        run(range(2,11))
