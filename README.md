# मुंबई · Rahul delivers Mumbai

A 3D riding game that runs in the browser. Rahul delivers Blinkit and Zomato orders on a Yulu bike across all of Mumbai and Navi Mumbai. It uses three.js and plain JavaScript modules, with no build step.

## Run it

You need Node.js. There is nothing to install.

    npm start

Then open http://localhost:8123. Opening `index.html` directly from disk does not work, because browsers block modules on `file://`.

## Put it online

It is a static site, so any static host works.

- **GitHub Pages:** Settings → Pages → Deploy from a branch → `main`, `/ (root)`.
- **Netlify:** import the repository. `netlify.toml` is already set up.

Each player's story is saved in their own browser (localStorage). There is no server or database.

## What is where

| Path | Contents |
| --- | --- |
| `index.html`, `css/` | Page, menus, credits |
| `js/main.js` | Start-up, main loop, map, controls, settings |
| `js/core.js` | Materials, lighting, sky, post-processing |
| `js/world.js`, `js/cell.worker.js`, `js/mesher.js` | City streaming and building/road geometry |
| `js/actors.js`, `js/people.js` | Traffic, trains, pedestrians |
| `js/bike.js` | Yulu bike, riding physics, cameras, delivery kits |
| `js/story.js`, `js/lines.js` | Missions, shops, dialogue |
| `js/audio.js` | Sound |
| `data/` | Packed city map tiles |
| `models/`, `tex/`, `lib/` | Models and voices, textures, three.js and fonts |
| `tools/` | Scripts that made the assets, and browser checks |
| `trailer/` | Scripts for the trailer (unfinished) |

`tools/` and `trailer/` are kept for reference and are not needed to run or deploy the game. They expect downloaded source files that are not in this repository, a working folder with `game` linked to this one, and in `trailer/` the original folder layout, so they will not run as they stand.

## Credits and licences

See [CREDITS.md](CREDITS.md). Third-party material keeps its own licence. **Two of the Hindi voices are CC BY-NC-SA 4.0, which does not allow commercial use**; replace `models/voices.mp3` before using the game commercially.

A fan-made game. Not made, endorsed or sponsored by Blinkit, Zomato, Yulu, Rockstar Games or any restaurant shown. Their names belong to them.
