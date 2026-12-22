from pathlib import Path
s=Path('candidate.js').read_text().replace('if(!phase&&launched','if(!siege&&gameTime>200000)phase=2;\n if(!phase&&launched').replace('for(const id of [...(siege?', 'for(const id of [...(siege?[]:["R-Vehicle-Prop-Halftracks","R-Vehicle-Body05","R-Vehicle-Prop-VTOL","R-Struc-VTOLFactory","R-Struc-VTOLPad","R-Wpn-Bomb05"]),...(siege?').replace('Math.min(50,getStructureLimit(pad,me))','2')
s+='\nfunction checkAir(){debug("DRILL "+[gameTime,phase,built(FACTORY).length,built(airPlant).length,built(pad).length,enumDroid(me).filter(d=>d.isVTOL).length])}\nsetTimer("checkAir",30000);'
Path('late.js').write_text(s)
