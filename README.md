# Geography made visible

Created and developed by Ismail Olajide.

An interactive, visual guide to geography: 9 subjects and 137 moving sub-topics, a world atlas and a remote sensing lab. It is plain HTML and JavaScript. There is nothing to build.

## Live site

https://ismail26.github.io/Geography-Learn/

Every push to `main` publishes the site through the workflow in `.github/workflows/pages.yml`. This needs **Settings > Pages > Source** set to **GitHub Actions**.

## Try it on your computer

Run `python3 -m http.server` in this folder and open `http://localhost:8000`.

## What is where

| File | What it holds |
|---|---|
| `index.html` | Page layout and styles |
| `js/catalog.js` | Table of contents: subjects, topics, sub-topics |
| `js/geo-physical.js` | Landforms, water, weather and climate visuals |
| `js/geo-human.js` | Environment, people, places, maps and GIS visuals |
| `js/book.js`, `js/topics.js`, `js/rs-visuals.js` | Remote sensing visuals |
| `js/engine.js` | 3D landscapes, globe and world maps |
| `js/shell.js` | Navigation, player, search, atlas |
| `js/world.js` | Country data |
| `js/live.js` | Live map: public basemaps, NASA daily pictures, earthquakes from USGS |
| `js/live3d.js` | Real 3D: MapLibre with OpenFreeMap buildings and AWS terrain heights, no keys |
| `js/talk.js` | Suggestion box and support button. Put the Web3Forms key in `KEY` and the tip page address in `SUPPORT` |
| `js/photo.js`, `photos/` | Realistic views: ray-traced frames and the player that animates them |
| `tools/render/` | Blender scripts that made those frames |
| `lab.html`, `js/app.js` | Remote sensing lab |
| `art/` | Pre-rendered pictures and thumbnails |

## Add a sub-topic

1. Add an entry to `js/geo-physical.js` or `js/geo-human.js`:

   ```js
   myidea: {
     t: 'Title', lo: 'Left end', hi: 'Right end', v: .5,
     p: 'Plain words.', a: 'A comparison.', f: 'Technical note.', k: 'search words',
     d(v, t) { /* v is the slider, 0 to 1; t is seconds. Draw on a 640 x 400 stage. */
       return 'One sentence about what the picture shows now.' }
   },
   ```

2. List it in `js/catalog.js` as `['Label', 'myidea']`.
3. Save a 480 x 300 picture as `art/thumbs/myidea.webp`.

Use `g3: 1` for a 3D landscape and `gl: 1` for the globe. The existing entries show how.

## Licence

- **Code:** [MIT](LICENSE).
- **Text and pictures:** [CC BY 4.0](LICENSE-CONTENT.md). Reuse them freely, with credit to Ismail Olajide.
- **Other people's data, images and models** keep their own terms, listed in [CREDITS.md](CREDITS.md).

## Phone app

The site can be added to a phone's home screen. `manifest.webmanifest` names the app and its icons, `sw.js` keeps it working without internet, and `js/install.js` runs the "Put it on your phone" section. On each publish, `tools/publish.py` lists the files that can be saved. Live map pictures are never saved, because they belong to the services that provide them.
