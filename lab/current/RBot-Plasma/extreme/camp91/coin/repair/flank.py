from pathlib import Path
s=Path('balanced.js').read_text()
s=s.replace('brandActive?84:103','brandActive?84:88').replace('brandActive?400:455','brandActive?400:415').replace('!brandActive||funds<120||crews>=10','funds<120||crews>=(brandActive?10:5)')
s=s.replace('contact?clamp((south?contact.y:mapHeight-1-contact.y)+3,12,105):35','contact?clamp((south?contact.y:mapHeight-1-contact.y)-3,12,97):35')
s=s.replace('!brandActive&&brandCharge&&(!contact||t>850)','!brandActive&&brandCharge&&(!contact||t>850&&army.length>95||t>1250)')
s=s.replace('...armorPath]', '...armorPath.slice(0,5),"R-Sys-MobileRepairTurret01",...armorPath.slice(5)]')
Path("advance.js").write_text(s)
Path("fast.js").write_text(s.replace('Math.random()<0.5?"Brandox3":"Classic"','"Classic"'))
