# Rebuilding the simulator

For ordinary use, open the parent folder’s Simulator.html directly. Keep it in place. It contains the CAD mesh, glTF characters, textures, frozen model, precomputed signals and decoded reports needed for a portable rebuild.

## Edit and rebuild

With Node.js and npm, open a terminal in Source and run the commands below. Only the dependency installation needs a network connection.

```
npm ci --no-audit --no-fund
node build.mjs
node physics-test.mjs
node verify.mjs
```

The new Simulator.html and Credits.txt are written in Source. The original files one level up remain untouched. The test uses local Chrome through Playwright. The hash fragment #review enables deterministic frame stepping for tests. To render a new silent, captioned MP4, run `node film.mjs` with FFmpeg on PATH. It writes Walkthrough.mp4 in Source. Camera geometry and the sensor display are in stage.js, rigging is in actors.js, and room meshes are in room.js. The interface logic is in main.js and phone.js.

## Change the radio model

Edit the layer stacks, material constants, point trajectories, mirror paths and complex transmission calculation in `propagation.mjs`. Dimensions are in metres and frequencies in Hz. Coordinate changes to the room or antenna must also be reflected in the geometry. The layer and frequency controls, graph and spatial map are in `instrument.js` and `index.html`. The animated crests and schematic rays live in `waves.js`. Visual speed and spacing are independent of the phase calculation.

`physics-test.mjs` compares the layered media calculation with an independent transfer matrix implementation and checks power conservation, path lengths, delay, reflection switches and exported fields against the embedded scenarios. Update the reference cases deliberately if changing the geometry or materials. The browser test also checks the heatmap, scenario changes, the empty room, independence of the phone and the CSV against the displayed sample.

## Regenerate the offline experiments

These optional steps require the original Thermite-V5 and Thermite-WallLab directories alongside Thermite-Studio, plus Python 3.11 or newer with NumPy, the original Zenodo 10779256 v1.0 archive named uwb.zip in Source, and a C++17 compiler. The original workspace also has a build pipeline in work/studio with paths set for that workspace.

1. Run `python -B source.py` to verify the original archive MD5 and extract selected windows into a local cache.
2. Compile decode.cpp into decode.exe using a C++17 compiler such as `zig c++ -O2 -std=c++17 -o decode.exe decode.cpp`. It includes the unmodified V5 radar.h.
3. Run `python -B signals.py` to verify model hashes, calculate features and decisions, and drive the serial decoder. The script generates data.json. When present it replaces the embedded experiment data in the rebuild.
4. Repeat the rebuild and tests. If scenarios or expected decisions change, update the associated interface text, assertions and review notes.

The separate people.mjs script documents how the original CC0 character files were reduced and packed. It is not required for rebuilding. The signal code never trains or overwrites model files.
