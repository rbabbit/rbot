from pathlib import Path
s=Path('origLoop.cpp').read_text()
s=s.replace('#include "cmddroid.h"','#include "cmddroid.h"\n#include "droid.h"\n#include "structure.h"\n#include <array>\n#include <unordered_map>\nextern FILE *rbEvents();')
i=s.index('        static unsigned nextSnap')
j=s.index('syncDebug("End game state',i)
s=s[:i]+r'''
        {
          static std::unordered_map<unsigned,std::array<int,7>> prev;
          unsigned sum=0,num=0;
          for(int p=0;p<2;p++){
            for(auto *d:apsDroidLists[p]){
              auto *target=d->psActionTarget[0];
              auto act=int(d->action);
              auto &old=prev[d->id];
              int power=old[5]?old[5]:int(calcDroidPower(d));
              std::array<int,7> now={d->pos.z,act,int(d->order.type),int(target?target->id:0),int(d->rot.pitch),power,int(d->rot.roll)};
              if(now!=old){
                fprintf(rbEvents(),"D %u %u %d %d %d %d %d %d %d\n",gameTime,d->id,now[0],now[1],now[2],now[3],now[4],now[5],now[6]);
                old=now;
              }
              num++;sum+=d->id*31u+d->pos.x*17u+d->pos.y*103u+d->body*67u;
            }
            for(auto *s:apsStructLists[p]){
              auto &old=prev[s->id];
              std::array<int,7> now={int(s->asWeaps[0].rot.direction),int(s->currentBuildPts),int(s->pStructureType->buildPoints),int(s->structureBody()),int(s->status),s->pos.z,0};
              if(now!=old){
                fprintf(rbEvents(),"S %u %u %d %d %d %d %d %d\n",gameTime,s->id,now[0],now[1],now[2],now[3],now[4],now[5]);
                old=now;
              }
              num++;sum+=s->id*31u+s->pos.x*17u+s->pos.y*103u+s->body*67u;
            }
          }
          fprintf(rbEvents(),"T %u %u %u\n",gameTime,num,sum);
        }
        '''+s[j:]
Path('loop.cpp').write_text(s)
s=Path('origProjectile.cpp').read_text().replace('static uint32_t projectileTrackerIDIncrement',r'''
FILE *rbEvents(){static FILE* fp=fopen("world.txt","w");return fp;}
static uint32_t projectileTrackerIDIncrement''')
i=s.index('syncDebugProjectile(&stableProj')
s=s[:i]+r'''
    fprintf(rbEvents(),"L %u %u %u %u %u %d %s %d %d %d %d %d %d %d\n",fireTime,stableProj.id,stableProj.psSource?stableProj.psSource->id:0,psTarget?psTarget->id:0,gameTime,player,psStats->id.toUtf8().c_str(),stableProj.pos.x,stableProj.pos.y,stableProj.pos.z,target.x,target.y,target.z,weapon_slot);
    '''+s[i:]
s=s.replace('spawnedProjectile = proj_InFlightFunc(psObj);',r'''spawnedProjectile = proj_InFlightFunc(psObj);
        if(psObj->state!=PROJ_IMPACT)fprintf(rbEvents(),"P %u %u %d %d %d\n",psObj->time,psObj->id,psObj->pos.x,psObj->pos.y,psObj->pos.z);''').replace('proj_ImpactFunc(psObj);',r'''fprintf(rbEvents(),"I %u %u %d %d %d %u\n",psObj->time,psObj->id,psObj->pos.x,psObj->pos.y,psObj->pos.z,psObj->psDest?psObj->psDest->id:0);
        proj_ImpactFunc(psObj);''')
Path('projectile.cpp').write_text(s)
