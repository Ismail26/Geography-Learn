# Realistic views

`scenes.py` describes each landscape, `bl.py` holds the terrain, water, sky and forest helpers, and `go.py` renders frames with Blender's Python module (`pip install bpy==5.1.0`, Python 3.13). `pack.py` turns frames into `photos/NAME.js`. `ex.py` exported the EZ-Tree models. These scripts are kept as a record; paths inside them point to the machine they were made on and need changing first.

The weather scenes are separate: `sky.py` builds volumetric clouds, the cold front, the rain shadow mountain and the two lowest frames of the atmosphere climb (`python sky.py WIDTH HEIGHT SAMPLES OUTDIR scene:value`). `atm.py` computes the views from 12 to 120 km up with a light-scattering model (`python atm.py OUTDIR 12 22 35 50 70 90 120`).

`land4.py` renders the twelve months of the seasons valley and the greenhouse-effect town (`python land4.py WIDTH HEIGHT SAMPLES OUTDIR season:0.5 greenhouse:1`). `sat.py` builds the satellite-style map of a high and a low, and `earth.py` the Earth and cloud textures for the turning globe; both need the example images from the `three-globe` npm package.

`land5.py` renders the seven latitudes for the Sun-angle topic and the cutaway Pacific for El Nino (`python land5.py WIDTH HEIGHT SAMPLES OUTDIR sunang:0.5 enso:1`). The Coriolis and rain-belt topics draw on the same turning globe as the wind cells, so they have no picture files of their own.

Water topics: `dem.py` carves a landscape with the stream-power erosion law and works out its drainage (D8), `land6.py` renders it with the groundwater cutaway and the tidal harbour (`python land6.py WIDTH HEIGHT SAMPLES OUTDIR basin:0 aquifer:0.5 tide:1`), and `basinpack.py` tints each outlet's basin and exports real drainage areas and raindrop paths.

Places and the last Water topics: `land7.py` renders real mountain and river regions from NASA elevation and imagery, a lagoon city, a flooding village, a town growing beside a storm river and the water-budget tanks (`python land7.py WIDTH HEIGHT SAMPLES OUTDIR relief:0.4 lagos:0 flood:0.5 hydro:21 budget:1`). `flat7.py` makes the satellite Mercator map, the movable Greenland and the night-lights cities.

Maps and the satellite-hydrology topics: `land8.py` renders the reservoir, drying field, clear-to-muddy river, farmland from the air and the hills that flatten into a contour map (`python land8.py WIDTH HEIGHT SAMPLES OUTDIR lake:0.5 soil:0.4 rivcol:1 air:0 contour:0.5`). `flat8.py` makes the night lights, the Robinson base maps and the British Isles from above.
- `land9.py`: savanna food chain (modelled animals), forest regrowth, islands, soil pit, carbon coast, wildfire, change from above.

People topics: `land10.py` renders the hot city from afternoon to dawn (plus its thermal pass), three city models, central places, farm rings, the spread map and the four ocean crossings.

GIS topics: `land11.py` renders one town straight down and at an angle, and exports its heights, land cover, roads and buildings. The GIS tools in `js/photo.js` run live on that data.

How satellites see: `land12.py` renders the two spacecraft, the GIS town from midday to midnight, its radar view, four radar targets, a 45-degree mountain and the lidar wood with its point cloud.

Moving animals: `an_bake.py` and `an_lynx.py` read the models from local clones of fur-loop (CC0) and animaJS (MIT), `beasts.py` repaints and poses them, `savrun.py` renders the 72-frame loop and `packmove.py` cuts it into tiles.

Radar and air photos: `land13.py` renders the forest cutaway, the InSAR volcano with its heights, the single tree for the lidar pulse and the city from straight above.

Light and plants: `land14.py` renders the seven-step landscape, the leaf, soil and water strips, the lake from calm to rough, the hot iron ball, the drying maize with its NDVI pass and the single leaf.

Image quality: `land15.py` renders the virus, bacterium, hair and apple used as rulers for light waves, the beach under three skies, the field spectrometer and the forested hills with and without slope shading.

Map making: `land16.py` renders one landscape from straight above and saves its true land cover; `packscape.py` adds simulated red and near-infrared bands and cuts the seven close-ups. The classifiers themselves run in `js/photo.js`.

Spectra: `land17.py` renders the prism bench and the ground inside one satellite pixel; `pack17.py` packs them and measures the plant share from the pictures.

Last six: `land18.py` renders the globe peeled into gores, the valley under six Sun heights and the mountain with three minerals; `pack18.py` packs them. The day of heat, the growing settlement and the image alignment reuse earlier scenes.

Rivers and mountains, second version: `land19.py` rebuilds the six regions from heights in metres (ITU-R P.1511-2, 5 arc-minutes, extracted from the itur 0.4.0 package) with one vertical factor, `VE=3`. It also writes the true-scale section shown on the picture. Rivers and lakes are Natural Earth 1:10m.

Third version, in use: `land20.py` keeps those heights but goes back to whole-region views, with `VE=6`.
