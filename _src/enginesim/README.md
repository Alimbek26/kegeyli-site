# Engine simulator (lab/engine/): how the WebAssembly files are made

The page `lab/engine/` (`_src/enginesim.py`) runs **engine-sim by AngeTheGreat (Ange Yaghi)**, MIT licence
(`LICENSE-engine-sim.txt`). The program also contains piranha, simple-2d-constraint-solver and csv-io (MIT, same
author) and flex's FlexLexer.h (BSD): all notices are in `THIRD-PARTY-NOTICES.txt` (shown on the page under "Licences";
keep it next to the files and keep the credit on the page). The original is a Windows
desktop program in C++. Here only its physics, sound and engine-script parts are compiled to WebAssembly; the
Windows window, DirectX pictures and DirectSound are replaced by `bridge.cpp` (a few plain C functions) and by the
page itself (pictures, gauges, Web Audio).

The finished files live in `files/enginesim/` and are committed as they are (the website build does not compile C++):
`enginesim.js` + `enginesim.wasm` (the program), `enginesim.data` (engine scripts and exhaust sound samples),
`worker.js` (runs the engine off the page's main thread), `worklet.js` (plays the sound on the audio thread; the
worker sends sound to it directly and makes exactly as much as is played).

## Rebuild (only needed when changing the C++ side)

Tested on Ubuntu 24.04 with the system packages `emscripten` (3.1.6), `clang`, `flex` and `bison`.

```sh
export WORK=$HOME/es && mkdir -p $WORK/gen && cd $WORK
git clone --recurse-submodules https://github.com/ange-yaghi/engine-sim   # commit 85f7c3b959a908ed5232ede4f1a4ac7eafe6b630
cd engine-sim && git apply <repo>/_src/enginesim/engine-sim.patch
(cd dependencies/submodules/piranha && git apply <repo>/_src/enginesim/piranha.patch)
(cd dependencies/submodules/simple-2d-constraint-solver && git apply <repo>/_src/enginesim/scs.patch)
cd dependencies/submodules/piranha
flex -o $WORK/gen/scanner.auto.cpp --header-file=$WORK/gen/scanner.auto.h flex-bison/scanner.l
bison -o $WORK/gen/parser.auto.cpp --defines=$WORK/gen/parser.auto.h flex-bison/specification.y
sh <repo>/_src/enginesim/build.sh native   # optional: $WORK/out/native/es assets/main.mr out.wav (run inside engine-sim/)
sh <repo>/_src/enginesim/build.sh web      # makes $WORK/out/web/enginesim.{js,wasm,data}
cp $WORK/out/web/enginesim.* <repo>/files/enginesim/ && cp <repo>/_src/enginesim/worker.js <repo>/_src/enginesim/worklet.js <repo>/files/enginesim/
```

## What the patches change (all small, none change the physics)

- Windows-only C++: `__forceinline`, `__int64`, `\` in include paths, `extern constexpr` → `inline constexpr`,
  a struct moved out of a class and a template parameter renamed (clang is stricter than Visual Studio).
- piranha (the engine-script language): `std::filesystem` instead of Boost.
- Synthesizer: `renderAudioNonblocking()`, so sound is made on the same thread as the physics (no audio thread).
- `getGearCount()` on the transmission.
- `bridge.cpp` sets the sound leveller a bit lower than the desktop app (18000), so loud engines do not clip.

## Engines

Engines are the `.mr` scripts in `engine-sim/assets/engines/`; the page lists them in `ENGINES` (`_src/enginesim.py`).
Most have their own `main()` (engine + car + gearbox). Older scripts only describe the engine: list them as
`"file.mr|engine_node"` and the worker loads them with `set_engine(engine_node())` and the default car from bridge.cpp
(in use: BMW M52B28, Chevrolet 454). Not used: audi/i5 (stalls at idle), kohler/ and chevrolet/engine_03_for_e1 (copies).
The big aircraft engines (Radial-9, Merlin) need 3–6 s of cranking: the page keeps the starter on until the engine
catches (max 12 s). The script compiler keeps its output in a static object; bridge.cpp clears it before each load.

Speed: one second of a 4-cylinder engine at full quality takes about 0.7 s of one CPU core. The worker lowers the
physics rate by itself on slow devices (shown as "quality" on the page) and raises it again when there is room;
it never goes below what the engine needs (`setQ` in worker.js). Phones start at 75 %; the page remembers the quality
reached (localStorage `es_quality`) and pauses the engine when the tab is hidden.

Robustness: the worker paces the engine by the sound thread only while that thread really plays (its buffer goes down
within 0.3 s); otherwise it runs on the clock. Starter times count simulated seconds (`simT`), not clock time. If the
worker stops answering for 4 s while the page is visible, the page starts a fresh worker with the same engine (watchdog,
max 3 times in a row). A WebAssembly error in a frame is reported to the page (`crash`) instead of freezing.
Debugging: native AddressSanitizer build (clang + libclang-rt-18-dev) and Emscripten's `-fsanitize=address` both work.

## Caching and versions (Dec 2026)
The page loads `worker.js?v=<VER>&s=<wasm bytes>,<data bytes>`; VER is a hash of the five files in files/enginesim/
(computed in `_src/enginesim.py` at build time). The worker fetches the .wasm and .data itself (with a progress
message), keeps them in Cache Storage `es-files-<VER>` and deletes older `es-files-*` caches. After rebuilding the
WebAssembly files nothing else needs changing: the new hash makes every browser download the new files once.
