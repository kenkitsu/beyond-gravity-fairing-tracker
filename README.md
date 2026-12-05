# Fairing Tracker

Interactive 3D tracker of every 2025–26 launch flying a Beyond Gravity payload fairing (Ariane 6, Vega C, Atlas V 551, Vulcan, H3 HTV-X): reconstructed ascent, fairing jettison, both fairing halves falling to the sea with 3σ impact ellipses, live payload orbits (CelesTrak) and 2027 launches imported from Launch Library 2.

It is a static site: no build step, no server code.

## Deploy on GitHub Pages

1. Create a new repository on GitHub (public, or private on a plan that includes Pages).
2. Upload the **contents** of this folder to the repository root, keeping the `assets/` folder:
   `index.html`, `data.json`, `assets/`, `.nojekyll`, `README.md` (and `tools/` if you want the data pipeline in the repo).
   On github.com: *Add file → Upload files*, drag everything in, *Commit changes*.
3. Go to *Settings → Pages*, set *Source* to **Deploy from a branch**, branch **main**, folder **/ (root)**, then *Save*.
4. After a minute the site is live at `https://<your-user>.github.io/<repository>/`.

Note: `.nojekyll` is a hidden file; if your file browser hides it, create it on GitHub with *Add file → Create new file* and the name `.nojekyll` (empty content).

## What loads live once deployed

- **Payload orbits**: CelesTrak element sets (celestrak.org), cached in the browser for 2 hours. If CelesTrak is unreachable, modelled orbits are shown and labelled.
- **Upcoming launches**: Launch Library 2 (ll.thespacedevs.com), refreshed every 12 hours (the free tier allows 15 requests per hour; the app uses 4 per refresh). If it is unreachable, the snapshot in `data.json` is used.
- **Libraries and fonts** from cdnjs, jsDelivr and Google Fonts.

To test locally, serve the folder over HTTP instead of opening the file directly, e.g. `python3 -m http.server 8000` and open http://localhost:8000.

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole app (HTML, CSS, JavaScript) |
| `data.json` | Reconstructed trajectories, fairing falls, ellipses, modelled orbits, 2027 snapshot, changelog |
| `assets/` | Earth day (4k + 1k preview), night lights (4k + 1k), ocean mask, relief and star-sky textures |
| `tools/` | Python pipeline that produces `data.json` (optional) |

## Updating the data (optional)

Requires Python 3.10+ with `numpy`.

```bash
cd tools
python3 assemble.py      # merge results/*.json into data.json (copy results/*.json next to the scripts first)
python3 model.py         # add modelled payload orbits
python3 upcoming.py      # add the upcoming-launch snapshot and changelog
cp data.json ../data.json
```

- `missions.py` holds every launch: event times, official altitudes, confidence and sources. Add a flown launch here (or move a predicted one here once its official timeline is published), then run `build.py` to fit and simulate it and `assemble.py` to rebuild `data.json`.
- `sim.py` is the physics core (3-DOF ascent, J2 gravity, US-1976 atmosphere, ballistic fall); `build.py` fits each mission and runs the Monte Carlo.
- `standalone.py` produces a single self-contained HTML file with data and images embedded.

## Accuracy

Splash points and ellipses are engineering estimates, not range-safety products; do not use them for navigation. Each launch's confidence and sources are shown in the app.

## Credits

Earth textures: NASA Blue Marble / Black Marble (via three-globe). Launch schedule: Launch Library 2 by The Space Devs. Orbital elements: CelesTrak. 3D: three.js; orbit propagation: satellite.js.
