#!/bin/sh
# Builds the engine simulator for the website. See README.md in this folder for the full steps.
# usage: WORK=/some/folder sh build.sh native|web   (WORK holds the engine-sim clone, gen/ and out/)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$HOME/es}
ES=$WORK/engine-sim; D=$ES/dependencies/submodules; G=$WORK/gen
CORE=$(grep -o "src/[a-z_0-9]*\.cpp" $ES/CMakeLists.txt | sed -n '1,41p' | sed "s#^#$ES/#")
SCR=$(ls $ES/scripting/src/*.cpp)
PIR=$(grep -o "src/[a-z_0-9]*\.cpp" $D/piranha/CMakeLists.txt | sort -u | sed "s#^#$D/piranha/#")
SCS=$(grep -o "src/[a-z_0-9]*\.cpp" $D/simple-2d-constraint-solver/CMakeLists.txt | sed "s#^#$D/simple-2d-constraint-solver/#")
CSV="$D/csv-io/src/information.cpp $D/csv-io/src/csv_data.cpp"
INC="-I$D -I$D/piranha/include -I$D/piranha/dependencies/libraries/flex/include -I$G -I$ES/include"
SRC="$CORE $SCR $PIR $SCS $CSV $G/scanner.auto.cpp $G/parser.auto.cpp $HERE/bridge.cpp"
mkdir -p $WORK/out/$1
if [ "$1" = native ]; then
  OBJ=""
  for f in $SRC; do o=$WORK/out/native/$(echo $f | md5sum | cut -c1-10).o; [ -f $o ] || clang++ -std=c++17 -O2 -w $INC -DATG_ENGINE_SIM_PIRANHA_ENABLED -DNDEBUG -include cstring -include cmath -include math.h -include cstdlib "-D__int64=long long" "-D__forceinline=inline __attribute__((always_inline))" -c $f -o $o & OBJ="$OBJ $o"; done; wait
  clang++ $OBJ -o $WORK/out/native/es -lpthread
fi
if [ "$1" = web ]; then
  OBJ=""
  for f in $SRC; do o=$WORK/out/web/$(echo $f | md5sum | cut -c1-10).o; [ -f $o ] || em++ -std=c++17 -O3 -w $INC -DATG_ENGINE_SIM_PIRANHA_ENABLED -DNDEBUG -include cstring -include cmath -include math.h -include cstdlib "-D__int64=long long" "-D__forceinline=inline __attribute__((always_inline))" -c $f -o $o & OBJ="$OBJ $o"; done; wait
  mkdir -p $WORK/out/fs/es $WORK/out/fs/assets
  cp -r $ES/es/. $WORK/out/fs/es/; cp -r $ES/assets/engines $ES/assets/themes $WORK/out/fs/assets/ 2>/dev/null || true
  cp $ES/assets/main.mr $WORK/out/fs/assets/
  em++ $OBJ -O3 -o $WORK/out/web/enginesim.js -s MODULARIZE=1 -s EXPORT_NAME=EngineSim -s ALLOW_MEMORY_GROWTH=1 -s INITIAL_MEMORY=67108864 \
    -s EXPORTED_FUNCTIONS='["_es_load","_es_name","_es_throttle","_es_starter","_es_ignition","_es_ignition_on","_es_gear","_es_dyno","_es_dyno_hold","_es_dyno_on","_es_dyno_rpm","_es_gear_get","_es_gear_count","_es_clutch","_es_clutch_get","_es_speed_kmh","_es_geom","_es_geom_size","_es_scope","_es_scope_size","_es_fires","_es_fires_size","_es_afr","_es_o2","_es_fuel_l","_es_fuel_reset","_es_timing_deg","_es_cycle_angle","_es_crank_journal_angle","_es_frame","_es_read_audio","_es_rpm","_es_manifold_kpa","_es_torque_nm","_es_power_kw","_es_redline","_es_cylinders","_es_displacement_l","_es_latency","_es_set_frequency","_es_frequency","_malloc","_free"]' \
    -s EXPORTED_RUNTIME_METHODS='["ccall","cwrap","UTF8ToString","FS"]' -s DISABLE_EXCEPTION_CATCHING=0 \
    --preload-file $WORK/out/fs@/
fi
