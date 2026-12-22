$1=="T"{t=$2}
$2!=side && ($1=="D"||$1=="S"){target[$3]=$1;kind[$3]=$12}
$2!=side&&$1=="S"&&$12=="A0RepairCentre3"{
 x[$3]=$4/128;y[$3]=$5/128
 if(!was[$3,$8]++){print "BAY",t,$3,x[$3],y[$3],$8;fflush()}
}
$2!=side&&$1=="D"&&$12!="none"&&$14!="CyborgLegs"{
 if(!fixed&&$7<$8*.7){low[$3]=$7;when[$3]=t}
 if(!fixed&&low[$3]&&$7>low[$3]&&t>590000)for(i in x){
  if(($4/128-x[i])^2+($5/128-y[i])^2<6){
   if(!repair[$3]){print "HEAL",t,$3,$12,$7,$8,i,$15,$16;repair[$3]=t;fflush()}
   if($7>=$8*.99){print "FULL",t,$3,$12,$7,$8,i,$15,$16;fixed=$3;finish=t;fflush()}
  }
 }
 if(fixed==$3&&!fire&&$10>finish){print "FIRED",t,$3,$10;fire=1;fflush()}
}
$1=="D"&&$2==side&&$12=="Bomb5-VTOL-Plasmite"{
 if(!seen[$3]++)n++
 if($10>0&&$10!=prev[$3]){print "SHOT",t,$3,$11,target[$11],kind[$11],int($4/128),int($5/128);prev[$3]=$10}
}
END{print "BUILT",n}
