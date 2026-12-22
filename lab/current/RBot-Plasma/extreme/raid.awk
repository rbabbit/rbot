$1=="T"{t=$2;next}
$2!=side && ($1=="D"||$1=="S"){target[$3]=$1;kind[$3]=$12;x[$3]=int($4/128);y[$3]=int($5/128);next}
$1=="D"&&$2==side&&$12=="Bomb5-VTOL-Plasmite"{
 if(!seen[$3]++)n++
 if($15==31&&!pat[$3]++)print "PATROL",t,$3,int($4/128),int($5/128)
 if($10>0&&$10!=prev[$3]){
 print "SHOT",t,$3,$11,target[$11],kind[$11],int($4/128),int($5/128),x[$11],y[$11],$15
 prev[$3]=$10
 }
}
END{print "BUILT",n}
