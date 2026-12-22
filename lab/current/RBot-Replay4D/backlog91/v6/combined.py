from pathlib import Path
s=Path('loop.cpp').read_text()
old=Path('origLoop.cpp').read_text()
i=old.index('        static unsigned nextSnap')
j=old.index('syncDebug("End game state',i)
s=s.replace('fprintf(rbEvents(),"T %u %u %u\\n",gameTime,num,sum);','(void)sum;(void)num;').replace('rbEvents(),"D ','rbEvents(),"d ').replace('rbEvents(),"S ','rbEvents(),"s ').replace('int(s->asWeaps[0].rot.direction)','(s->asWeaps[0].nStat || s->pStructureType->id.toUtf8().startsWith("Sys-Senso") ? int(s->asWeaps[0].rot.direction):0)')
s=s.replace('syncDebug("End game state',old[i:j].replace('fopen("world.txt","w")','rbEvents()')+'syncDebug("End game state')
s=s.replace('s->pStructureType->id.toUtf8().startsWith("Sys-Senso")','s->pStructureType->id.toUtf8().find("Sys-Senso")==0')
Path('loop.cpp').write_text(s)
