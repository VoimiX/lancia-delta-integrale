# Lancia Delta HF Integrale Evoluzione

**[Open the 3D model in your browser](https://voimix.github.io/lancia-delta-integrale/)** · [Download the offline viewer](https://raw.githubusercontent.com/VoimiX/lancia-delta-integrale/main/model/Delta-Integrale-Martini.html) · [Download the project ZIP](https://github.com/VoimiX/lancia-delta-integrale/archive/refs/heads/main.zip)

[![Open the interactive 3D viewer showing Martini Racing’s Lancia Delta No. 4 and its controls](previews/hero_2.png)](https://voimix.github.io/lancia-delta-integrale/)

**Polygon count** · **681,828 faces** in Blender and **1,336,162 triangles** in the GLB and browser viewer, excluding the studio.

**All improvements are welcome!** Feel free to suggest changes or submit a pull request.

## The car behind the model

This model recreates the **[Lancia Delta HF Integrale 16V Evoluzione](https://www.media.stellantis.com/em-en/lancia/press/lancia-synonymous-with-rally-in-the-world)** in Group A rally trim. Didier Auriol and co-driver Bernard Occelli drove [Martini Racing’s No. 4](https://www.juwra.com/monte_carlo_1992_entries.html) to [victory in the 60th Rallye Automobile de Monte-Carlo](https://acm.mc/en/edition/93rd-rallye-automobile-monte%E2%80%91carlo/fan-experience/honours/) in January 1992. [A period photograph on the Col de Turini](https://www.gettyimages.ie/detail/news-photo/didier-auriol-and-co-driver-navigator-bernard-occelli-from-news-photo/2174174031) shows the car in its white, red and blue livery.

The 3D geometry was built from scratch in Blender. The [first Python script](blender/delta_motion.py) starts with an empty scene and builds the base car. The [second script](blender/corners.py) refines the body panels, lights, mirrors and cockpit. [Four-view drawings of the Evoluzione](https://getoutlines.com/blueprints/car/lancia/lancia-delta-hf-integrale-evoluzione.gif) provided a guide to the body proportions. Where photographs of No. 4 leave details hidden, the model draws on other Group A cars and production Delta parts.

## Explore the car

Click the preview above to open the car in a WebGL 2 browser. Drag to rotate and use the scroll wheel or pinch to zoom. Jump to the [front bumper](https://voimix.github.io/lancia-delta-integrale/#bumper), [rear quarter](https://voimix.github.io/lancia-delta-integrale/#quarter), [handbrake and shifter](https://voimix.github.io/lancia-delta-integrale/#handbrake) or [cockpit mirror](https://voimix.github.io/lancia-delta-integrale/#mirror).

For offline use, save `model/Delta-Integrale-Martini.html` and open it locally. This single file includes the car, textures and viewer. If your browser displays the HTML source, save it with the `.html` extension.

| Control | What to try |
| --- | --- |
| **Start** and **Stop** | Turn the car slowly through a full revolution in 36 seconds. Drag to stop. |
| **Left door**, **Hood**, **Right door** | Click a panel on the car or use its button. Each hinge moves independently. |
| **Headlights** and **Lights** | Select the close-up, then click any of the four lenses to toggle the headlights. |
| **Hazards** | Click an amber indicator or the hazard switch in **Details → Center console**. Look for the double triangle on the fourth key from the left in the upper row. |
| **Grille** | Move sideways to see the radiator behind the individual blades. |
| **Details → Left mirror** or **Right mirror** | Open the door while watching the reflection. Close views use live reflections. Distant views use the studio environment. |
| **Details → Mirror housing**, **Mirror bracket** and **Windshield** | Inspect the exterior fairing and both sides of the rearview mirror mounting. |
| **Details → Front fender** | Follow the seam from the hood around the headlight surround, then raise the hood. |
| **Details → Bumper inlets** | Look through the wire screen beside the indicator. Click the amber lens to start the hazards. |
| **Details → Rear quarter** | Follow the crease above the rear wheel to the taillight. Click its amber lens to stop the hazards. |

For a direct link to a detail, append `#housing`, `#left-mirror`, `#right-mirror`, `#mirror`, `#bracket`, `#windshield`, `#fender`, `#bumper`, `#quarter`, `#cage`, `#cage-right`, `#handbrake`, `#panel` or `#console` to the online or local viewer URL.

## Files

| Path | Contents |
| --- | --- |
| [model/Delta-Integrale-Martini.blend](model/Delta-Integrale-Martini.blend) | Editable Blender scene with packed artwork, studio lights, 13 cameras and an animated service pose. |
| [model/Delta-Integrale-Martini.glb](model/Delta-Integrale-Martini.glb) | glTF 2.0 car with embedded textures and separate `Door_L`, `Door_R` and `Bonnet` clips. |
| [blender](blender) | Mesh, material and animation generators, editable livery scripts, base textures and finished paint maps. |
| [viewer](viewer) | Three.js viewer, controls, live mirror reflections, lighting and build scripts for the website and offline file. |
| [previews](previews) | [Original viewer screenshot](previews/hero_2.png), [front close-up](previews/frontDetail.png) and Blender Cycles renders of the [exterior](previews/hero.png) and [cockpit](previews/door.png). |
| [model/README.txt](model/README.txt) | Offline controls, reference photographs and notes on the accuracy of the reconstruction. |

In Blender the panels are closed at frame 1, open from frames 19 through 60 and closed again at frame 78. The HTML viewer adds mouse and touch controls, lights, flashing indicators and real-time reflections. The gear lever, handbrake and pedals are static.

## Reference notes

The cockpit layout draws on [Monte-Carlo on-board footage](https://www.dailymotion.com/video/xbjbdg) at 00:32–00:44 and a [second Group A car](https://www.lmpcars.com/2010/04/24/lancia-delta-integrale-gra/). The engine bay, instrument readings and sponsor placements include approximations. The [crossed red straps over the spare wheel](previews/spareStraps.png), paint chips, scuffs and small dents are artistic details.

[![Front three-quarter view of the Delta in WebGL, showing the four headlights, split grille and bumper inlets](previews/frontDetail.png)](previews/frontDetail.png)

| [Front bumper inlets](https://voimix.github.io/lancia-delta-integrale/#bumper) | [Rear quarter](https://voimix.github.io/lancia-delta-integrale/#quarter) |
| --- | --- |
| [![Wire screen and round fitting beside the amber indicator](previews/bumper.png)](https://voimix.github.io/lancia-delta-integrale/#bumper) | [![Rear quarter crease and the joint above the white bumper](previews/rearQuarter.png)](https://voimix.github.io/lancia-delta-integrale/#quarter) |
| The [stage photo](https://www.girardoarchive.com/item/en/1/767993/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) and [podium photo](https://www.girardoarchive.com/item/en/1/767989/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) show the inserts on No. 4. A [close-up of another Group A Delta](https://www.lmpcars.com/image/img_0477.jpg) helped with the mesh and the circular fitting. The depth, fasteners and wire spacing are estimates. | The [rear view of No. 4](https://www.girardoarchive.com/item/en/1/767991/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) shows how the crease runs into the taillight and where the stripes end. A [second car photographed from the side](https://images.collectingcars.com/019963/DSC09091.jpg?w=1920&q=75) helped with the shape of the wheel arch and the bumper joint. The panel profiles are approximate. |

The [side view on asphalt](https://www.girardoarchive.com/item/en/1/767994/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) and [snow stage](https://www.girardoarchive.com/item/en/1/767990/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) show No. 4 without long red mud flaps. They also show a ledge below the headlights and a lower valance that slopes back toward the wheels. In the model the bumper projects 53 mm beyond the outer headlight glass. This distance is an estimate based on the photographs.

| [Driver’s side](https://voimix.github.io/lancia-delta-integrale/#cage) | [Co-driver’s side](https://voimix.github.io/lancia-delta-integrale/#cage-right) |
| --- | --- |
| [![Driver’s door open, showing the roll cage and floor mounts](previews/cage.png)](https://voimix.github.io/lancia-delta-integrale/#cage) | [![Co-driver’s door open, showing the opposite door bars and sill mount](previews/cageR.png)](https://voimix.github.io/lancia-delta-integrale/#cage-right) |

Choose either picture to open that door in the viewer. The horizontal bar joins the front leg to the main hoop. Two diagonals meet at the sill. [See the front mounting foot up close](previews/cageFoot.png).

The [FIA record for A-5448](https://historicdb.fia.com/node/62058) lists three roll cage options for January 1992. The model follows [Abarth’s 07/07 VO drawings, PDF pages 131–133](https://historicdb.fia.com/sites/default/files/car_attachment/1731518401/homologation_form_number_5448_group_a.pdf#page=131). The door bars also appear in [photographs of Auriol’s Rally Argentina car](https://www.lmpcars.com/image/img_0516.jpg). The exact option on the Monte-Carlo winner remains unconfirmed. The positions of the mounts, welds, padding and harness anchors are estimates.

The model leaves the floor in front of the co-driver’s seat clear, as seen in [Auriol’s Rally Argentina car](https://www.lmpcars.com/image/img_0580.jpg). [FIA Appendix J, Article 253 §7 (1992)](https://historicdb.fia.com/sites/default/files/regulations/1448546912/annexe_j_1992.pdf#page=14) required both a fixed fire suppression system and a hand-held extinguisher accessible to both crew members. The rules left the mounting positions open. The model omits the bottles because their locations in No. 4 remain unconfirmed.

| [Handbrake and gear lever](https://voimix.github.io/lancia-delta-integrale/#handbrake) | [Cockpit](previews/door.png) |
| --- | --- |
| [![Flat black handbrake grip and ball-topped gear lever on the transmission tunnel](previews/handbrake.png)](https://voimix.github.io/lancia-delta-integrale/#handbrake) | ![Cabin seen through the driver's door](previews/door.png) |

The [driver’s side](https://www.lmpcars.com/image/img_0516.jpg) and [seat-level view](https://www.lmpcars.com/image/img_0519.jpg) of Auriol’s Argentina car show a low, forward-angled handbrake with a flat grip. The taller shifter has a slim dark shaft, a broad silver collar and a black ball. A [reproduction Group A mechanism](https://www.mccrally.com/products/handbrake-group-a-abarth) guided the bracket design. The Monte-Carlo footage leaves the lower tunnel out of frame, so the exact lengths, angle and fittings on No. 4 remain estimates.

| Exterior mirror | Rearview mirror |
| --- | --- |
| ![Left mirror fairing at the front of the side window](previews/mounted.png) | ![Cabin mirror in profile, including the roof bracket and screen support](previews/mirrorProfile.png) |
| The [side view](https://www.girardoarchive.com/item/en/1/767994/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) and [front view](https://www.girardoarchive.com/item/en/1/767993/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992) of No. 4 establish a close fit to the window corner. The [folds in the housing](https://www.lmpcars.com/image/img_0506.jpg) and [glass outline](https://www.lmpcars.com/image/img_0537.jpg) follow a different Group A Delta. The two fasteners follow a [reproduction part](https://www.scara73.com/shop/lancia/delta/exterior-styling/delta-specchietti-gr-a/). | The pressed bracket, spring stay and rubber pad are based on the [parts illustration](https://www.agearicambi.it/agea_foto/foto/176299180.jpg) and [Delta 831 mirror 176299180](https://www.agearicambi.it/dettart.jsp?idart=1045). The housing also draws on a [Group A cockpit photograph](https://www.lmpcars.com/image/img_0515.jpg). |

The mirror dimensions, angles, finish and fastening details are estimates. No dimensioned drawing of the mirrors on No. 4 was available. The hazard switch combines a period road-car key with a rally switch panel. Its exact position on No. 4 is unconfirmed.

## Rebuild

The supplied files in `model/` are ready to use. To change only the viewer, install Node.js and run the following from the repository root.

```sh
npm ci --prefix viewer
npm run build --prefix viewer
```

This writes `build/Delta-Integrale-Martini.html` from the supplied GLB. To preview the hosted version locally, run the following and open `http://127.0.0.1:8000/`.

```sh
npm run build --prefix viewer -- --pages
python -m http.server 8000 --bind 127.0.0.1 --directory build/pages
```

[GitHub Pages](.github/workflows/pages.yml) publishes the viewer on changes to `viewer/`, the model GLB or the deployment workflow on `main`. The browser loads the same GLB from a separate file, using gzip where supported.

To regenerate the Blender scene, GLB and viewer together, use a Python 3.11 virtual environment and the same npm dependencies.

```sh
python -m pip install -r requirements.txt
python blender/delta_motion.py release
python blender/corners.py patina release
npm run build --prefix viewer -- --rebuilt
```

The first Python pass builds the base car in `build/base/`. The second fits the final body panels, optics, mirrors and cockpit and writes the packed scene and exported car to `build/`. The checked-in textures are sufficient for both passes. Optional artwork authoring uses Windows fonts. Use `python blender/paintMaps.py --preview` to regenerate the paint maps separately in `build/maps/`.

## Verify

```sh
python tests/verify_model.py
python -m playwright install chromium
python tests/check_viewer.py
```

Pass `--rebuilt` to either test script to check `build/` instead of `model/`. The geometry test checks the embedded GLB, packed texture contents, panel motion, hood and mirror clearance, headlight and bumper profiles, sightlines through the grille and bumper screens, rear panel profiles, bumper seams, wheel openings, co-driver footwell clearance and both levers on the transmission tunnel. It also checks that the cage forms one connected assembly, that its feet meet the floor and that both doors clear the tubes throughout the sampled motion. The browser test covers a desktop window and an emulated touch viewport, including both direct links to the roll cage. Pass `--url http://127.0.0.1:8000/` to `tests/check_viewer.py` to test the hosted build instead. Set `CHROMIUM_PATH` to select an existing Chromium executable.

To render an inspection set from a rebuilt scene, run `python blender/study.py rebuilt full hero bumper rearQuarter cage cageR cageFoot handbrake mounted mirrorProfile cornerL driver panel door console`. Images are written to `build/previews/`.

The viewer bundles [Three.js](https://github.com/mrdoob/three.js). Its MIT license is embedded in the HTML. External reference photographs are linked to their original publishers.
