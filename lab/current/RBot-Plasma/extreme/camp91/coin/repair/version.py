from pathlib import Path
s=Path("e.js").read_text()
s=s.replace(' let support=units.filter(shell).length;\n const mortar=["Mortar3ROTARYMk1","Mortar1Mk1"].find(k=>componentAvailable(k));\n','')
s=s.replace('debug("BRAND_PATROL "+gameTime)','debug((brandActive?"BRAND_PATROL ":"CLASSIC_PUSH ")+gameTime)').replace('debug("BRAND "+[gameTime','debug((brandActive?"BRAND ":"CLASSIC ")+[gameTime')
s=s.replace('function brandBuild','// Keep tank production going throughout cannon fights. Only the patrol branch adds mobile mechanics.\nfunction brandBuild')
s=s.replace(' const point=(x,y)=>({x:x,',' // Reverse the direction of travel without swapping the lateral attack lane.\n const point=(x,y)=>({x,')
s=s.replace(' const leading=army.filter(d=>!shell(d)', ' const leading=army.filter(d=>!shell(d)')
s=s.replace(' const lane=brandActive?', ' // Classic follows contacts with a concentrated column. Brandox3 patrols the recorded lanes.\n const lane=brandActive?')
Path('balanced.js').write_text(s)
