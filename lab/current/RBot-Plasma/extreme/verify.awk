$1=="T"{t=$2}
$2==1 && ($1=="D"||$1=="S"){target[$3]=$1;kind[$3]=$12}
$1=="D"&&$2==0&&$12=="Bomb5-VTOL-Plasmite"{
 if(!seen[$3]++)n++
 if($15==3 && $11 && !orders[$3,$11]++)print "ORDER",t,$3,$11,target[$11],kind[$11]
 if($10>0&&$10!=prev[$3]){print "SHOT",t,$3,$11,target[$11],kind[$11],int($4/128),int($5/128);prev[$3]=$10}
}
END{print "BUILT",n}
