set -eu
for n in $(seq 1 300);do
 if [ -s "$1/$2.wzrp" ] && grep -q 'exited normally' "$1/$2.log";then
  bash raid.sh "$1" "$2" >"$1/$2.play"
  cp "$(head -1 "$1/$2.play")/evidence" "$1/$2.trace"
  exit
 fi
 sleep 2
done
