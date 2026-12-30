# Realistic views

`scenes.py` describes each landscape, `bl.py` holds the terrain, water, sky and forest helpers, and `go.py` renders frames with Blender's Python module (`pip install bpy==5.1.0`, Python 3.13). `pack.py` turns frames into `photos/NAME.js`. `ex.py` exported the EZ-Tree models. These scripts are kept as a record; paths inside them point to the machine they were made on and need changing first.

The weather scenes are separate: `sky.py` builds volumetric clouds, the cold front, the rain shadow mountain and the two lowest frames of the atmosphere climb (`python sky.py WIDTH HEIGHT SAMPLES OUTDIR scene:value`). `atm.py` computes the views from 12 to 120 km up with a light-scattering model (`python atm.py OUTDIR 12 22 35 50 70 90 120`).
