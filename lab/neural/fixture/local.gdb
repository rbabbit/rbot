set pagination off
set debuginfod enabled off
break *_Z16loadPlayerScriptRK8WzStringi12AIDifficulty
commands
silent
printf "Local fixture at script load player %d difficulty %d\n", $esi, $edx
disable 1
set $buf=(void*)malloc(256)
call (void)_ZN8WzStringC1EPKci($buf,"multiplay/skirmish/OPPONENT.js",-1)
set $loaded=(void*)_Z16loadPlayerScriptRK8WzStringi12AIDifficulty($buf,0,2)
printf "Local AI loaded %d\n", $loaded!=0
call (void)_ZN8WzStringD1Ev($buf)
call (void)free($buf)
continue
end
run
