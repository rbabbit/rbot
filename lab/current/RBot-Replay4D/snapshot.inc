        static unsigned nextSnap=0;
        if(gameTime>=nextSnap){
          static FILE *fp=fopen("world.txt","w");
          nextSnap=gameTime+500;
          fprintf(fp,"T %u\n",gameTime);
          for(int p=0;p<2;p++){
            for(auto *d:apsDroidLists[p]){
              auto &w=d->asWeaps[0];auto *t=d->psActionTarget[0];
              fprintf(fp,"D %d %u %d %d %u %u %u %d %u %u %s\n",p,d->id,d->pos.x,d->pos.y,d->rot.direction,d->body,d->originalBody,(int)d->droidType,w.lastFired,t?t->id:0,w.nStat?asWeaponStats[w.nStat].id.toUtf8().c_str():"none");
            }
            for(auto *s:apsStructLists[p]){
              auto *t=s->psTarget[0];
              fprintf(fp,"S %d %u %d %d %u %u %d %d %u %u %s\n",p,s->id,s->pos.x,s->pos.y,s->rot.direction,s->body,s->size().x,s->size().y,s->asWeaps[0].lastFired,t?t->id:0,s->pStructureType->id.toUtf8().c_str());
            }
          }
          fflush(fp);
        }
