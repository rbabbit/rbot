set -eu
root=/home/punkech
src=$PWD/$1/$2.wzrp
dir=$(mktemp -d "$root/checkplasma.XXXXXX")
echo "$dir"
cd "$dir"
mkdir -p home/maps home/replay/multiplay
cp "$src" home/replay/multiplay/duel.wzrp
cp "$root"/motion78/regen/*.wz home/maps/
cp "$root"/motion78/regen/trace .
cat >run <<'RUN'
set -eu
export HOME=$PWD/home LD_LIBRARY_PATH=/kit/lib
mkfifo world.txt
awk '$1=="T"{t=$2} $1=="D"&&$12=="Laser4-PlasmaCannon"||$1=="S"&&($12=="Emplacement-PlasmaCannon"||$12=="PillBox5"){print t,$0}' <world.txt >evidence &
job=$!
timeout 200 ./trace --datadir=/kit/data --configdir=$HOME --loadreplay=multiplay/duel.wzrp --headless --autogame --nosound --portmapping=false --gamelog-output=log > play.log 2>&1
wait $job
tail -4 play.log
RUN
docker run --rm --network none -v "$PWD":/verify -w /verify -v "$root"/rb-field-kit:/kit:ro rbfield:build bash run
