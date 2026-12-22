const fs=require('fs');let h=fs.readFileSync('Nav78.html','utf8')
for(const [a,b] of [
['return -(start+delta*v)*Math.PI/32768','return (start+delta*v)*Math.PI/32768'],
['let hull=angleAt(3)','let hull=Math.PI+angleAt(3)'],
['let targetAngle=aim','let targetAngle=aim'],
['tx=18;tz=47;dist=23;time=946;playing=false','tx=18.5;tz=37;dist=26;angle=Math.PI;pitch=.98;time=989;playing=false'],
['RBot vs Brandox3 | Map navigation','RBot vs Brandox3 | Corrected headings'],
['resize();mode=',"resize();showTech(false);mode="]
]){if(!h.includes(a))throw Error(a);h=h.replace(a,b)}
fs.writeFileSync('Heading78.html',h)
