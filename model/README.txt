Lancia Delta HF Integrale Evoluzione • Martini Racing • No. 4
Monte-Carlo 1992 • D. Auriol / B. Occelli

Getting started
===============

Open Delta-Integrale-Martini.html in a browser with WebGL 2. The offline
file contains all the geometry, artwork and controls. You can also view
the car online at https://voimix.github.io/lancia-delta-integrale/

Drag to orbit the car. Scroll or pinch to zoom. Select Overview to return
to the starting view. The doors, hood, lights and hazards keep their state.

Select Start in the upper right to rotate the car. One turn takes about
36 seconds. Stop holds the current angle. Start resumes the rotation.
Starting from an exterior close-up returns to the full car first. The
rotation control is hidden in the cockpit, at the instruments, center
console, handbrake, rearview mirror and mirror bracket. Dragging the car
or choosing another view stops rotation.

Click or tap either front door or the hood to open or close it. The buttons
work independently, including while the car rotates.

Lights and hazards
------------------

Click any of the four headlight lenses to toggle all four lamps. The Lights
button does the same. Select Headlights for a close-up and drag to see
the highlights move over the curved glass.

Select Hazards or click any amber indicator. The front, side and rear
indicators flash in sync. Repeat to turn them off. Hazards work independently
of the headlights and rotation.

In Details > Center console, look just below MARTINI RACING. Press the
fourth black key from the left in the upper row. It carries a double
triangle, moves inward and flashes with the indicators.

Inspection views
----------------

Select Grille to see the gaps between the bars and the radiator core
behind them. Move the camera sideways to see their depth. Select
Taillights and zoom in on a corner to inspect the lens texture.

Cockpit shows the driver's instruments, gear lever and navigator's
equipment. The car also includes the pedals and the gearbox housing.
Select Details > Dashboard to inspect the instrument surround.

In Details, select A-pillar, Paint and side sill, Left mirror, Right mirror
or Rearview mirror. Rotate the view to follow reflections on the glass
and bodywork. Mirror housing shows the exterior fairing from the left
pillar. Mirror bracket shows the mount under the roof. Windshield looks
at the glass from outside.

The side mirrors move with the doors. In close-up the HTML viewer renders
reflections of the scene. From farther away it uses the studio lighting
environment. Cycles calculates the reflections in Blender. How the GLB
mirrors look in another application depends on its renderer.

Select Details > Front fender to inspect the seam between the fender,
headlight surround and hood with the hood open or closed. Choose Bumper
inlets for the mesh beside the front indicator or Rear quarter for the
joint between the fender and bumper.

Add a fragment to the viewer address to go straight to a detail. For
example, open Delta-Integrale-Martini.html#cage to see the driver's side.

  #cage          Driver's door open, with the roll cage and sill in view
  #cage-right    Passenger door open, with the opposite side in view
  #handbrake     Handbrake and gear lever between the seats
  #bumper        Front bumper inlets
  #quarter       Rear quarter and taillight

Model files
===========

The car contains 681,828 faces in Blender and 1,336,162 triangles in
the GLB and browser viewer. These counts exclude the studio.

The browser draws the car in real time with Three.js and WebGL 2. Vertex
and fragment shaders handle geometry, materials and lighting. The viewer
uses the browser's graphics driver, which may run on a GPU or fall back
to software. The Blender previews use Cycles.

The GLB contains three independent animation clips, Door_L, Door_R and
Bonnet. On the Blender timeline, all three panels are closed at frame 1,
open from frames 19 through 60 and closed again at frame 78. The HTML
viewer adds the clickable controls, lights and flashing indicators.

The car behind the model
========================

Didier Auriol and Bernard Occelli won the 60th Rallye Automobile de
Monte-Carlo in January 1992 in Martini Racing's No. 4, a Group A Lancia
Delta HF Integrale 16V Evoluzione.
https://www.media.stellantis.com/em-en/lancia/press/lancia-synonymous-with-rally-in-the-world
https://www.juwra.com/monte_carlo_1992_entries.html
https://acm.mc/en/edition/93rd-rallye-automobile-monte%E2%80%91carlo/fan-experience/honours/
https://www.gettyimages.ie/detail/news-photo/didier-auriol-and-co-driver-navigator-bernard-occelli-from-news-photo/2174174031

The Python scripts build the geometry from scratch in Blender. Four-view
drawings of the Evoluzione guided the proportions. For details hidden in
the period photographs of No. 4, the model draws on other Group A Deltas
and diagrams of production parts.

Roll cage
---------

The model follows the Abarth drawings in FIA homologation A-5448,
extension 07/07 VO, pages 131–133 of the PDF. Each doorway has a low
horizontal bar and two diagonals that meet at a sill mount. The front
legs and main hoop meet the floor on flared feet. The returns around
the opening follow the pillars and roof.

The FIA lists three cage options from January 1992. The door bars agree
with the photographs of Auriol's Argentina car. The photographs of the
Monte-Carlo winner do not identify its exact cage option. The roof and
rear bracing follow the selected drawing. The locations of the joints,
mounts, padding and harness anchors are estimates fitted to this model.
https://historicdb.fia.com/node/62058
https://historicdb.fia.com/sites/default/files/car_attachment/1731518401/homologation_form_number_5448_group_a.pdf#page=131
https://www.lmpcars.com/image/img_0516.jpg
https://www.lmpcars.com/image/img_0519.jpg

Co-driver's footwell
--------------------

The clear floor in front of the co-driver's seat follows the 1992 Rally
Argentina car. FIA Appendix J, Article 253, section 7 required Group A
rally cars to have a fixed fire suppression system and at least one
hand-held extinguisher within easy reach of both crew members. The rules
did not specify mounting positions. The model omits the bottles because
their locations in the Monte-Carlo car remain unconfirmed.
https://www.lmpcars.com/image/img_0580.jpg
https://historicdb.fia.com/sites/default/files/regulations/1448546912/annexe_j_1992.pdf#page=14

Handbrake and gear lever
------------------------

The #handbrake view shows both levers. They are static. Photographs of
Auriol's 1992 Rally Argentina car show a low, forward-angled handbrake
with a flat grip. The taller shifter has a slim dark shaft, a broad silver
collar, a black ball and a rubber gaiter.
https://www.lmpcars.com/2010/04/24/lancia-delta-integrale-gra/
https://www.lmpcars.com/image/img_0516.jpg
https://www.lmpcars.com/image/img_0519.jpg

A reproduction Group A mechanism guided the design of the handbrake
bracket. The Monte-Carlo on-board footage leaves the lower tunnel out
of frame. The precise dimensions, angles and fittings on No. 4 are unknown.
https://www.mccrally.com/products/handbrake-group-a-abarth

Bodywork and bumpers
--------------------

The side photographs of No. 4 on asphalt and snow show the car without
long red mud flaps. The upper bumper projects beyond the headlight glass,
and the lower valance slopes back towards the wheels. The 53 mm projection
in this model is an estimate based on the photographs.
https://www.girardoarchive.com/item/en/1/767994/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992
https://www.girardoarchive.com/item/en/1/767990/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992

Monte-Carlo photographs show the inserts beside the front indicators
and how the rear fender meets the taillight.
https://www.girardoarchive.com/item/en/1/767993/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992
https://www.girardoarchive.com/item/en/1/767989/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992
https://www.girardoarchive.com/item/en/1/767991/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992

Close-ups of other Deltas show the mesh, the round fitting and the joint
between the bumper and the wheel arch. The recess depth, fasteners and
corner radii are approximate.
https://www.lmpcars.com/image/img_0477.jpg
https://images.collectingcars.com/019963/DSC09091.jpg?w=1920&q=75

Dashboard and instruments
-------------------------

The top of the dashboard flows into a common surround with recessed
instruments. Auriol and Occelli's Monte-Carlo footage at 00:32–00:44
shows the auxiliary gauge, switches and LANCIA lettering. It gives
only a partial view of the profile and dimensions.
https://www.dailymotion.com/video/xbjbdg

Hazard switch
-------------

In the road car's manual, switch D is fourth from the left in the row
above the heater controls. A photograph of a 1992 Delta Integrale
Evoluzione Martini 6 provided the shape of the black key and its double
white triangle.
https://www.notice-facile.com/en/manual/1315340/lancia%2Bdelta-1991
https://2.bp.blogspot.com/-YtwwwBl5Sqw/UySSKD3pr6I/AAAAAAAAD7E/OQfi0F9153s/s1600/IMG_0827.JPG

A photograph of another Group A car shows toggle switches under MARTINI
RACING. The viewer places the key in their upper row. Its location on
No. 4, size, travel and illumination are estimates.
https://www.lmpcars.com/image/img_0515.jpg

The 1992 FIA Group A rules cover controls and lighting in Appendix J,
Article 255, sections 5.7.4 and 5.8.5. These clauses do not specify
where the hazard switch must sit.
https://historicdb.fia.com/sites/default/files/regulations/1440578063/appendix_j_1992.pdf#page=33

Interior and taillights
-----------------------

The same Group A Integrale at LMP Cars supplied references for the
dashboard, pedal box and taillights.
https://www.lmpcars.com/image/img_0512.jpg
https://www.lmpcars.com/image/img_0548.jpg

Additional rally car photographs show the taillights and white rear panel.
https://girardo.com/car/1990-lancia-delta-hf-integrale-16v-group-a/
https://images.collectingcars.com/019963/DSC09089.jpg?q=75&w=1920

The Clubman Group A car in the second photograph was prepared for
competition in 2008 from a 1992 Delta.
https://collectingcars.com/for-sale/1992-lancia-delta-hf-integrale-evo

The seat positions, switch labels, instrument readings, sponsor placements
and gearbox casing are approximate. These photographs do not establish the
exact dimensions or equipment of No. 4. The pedals and instruments are
static. The gearbox model shows its casing only.

Mirrors
-------

Girardo's front and side views of Auriol and Occelli in Monte-Carlo show
how closely the mirrors fit the forward corners of the windows. The AFP
photograph shows part of the glass edge on the driver's side.
https://www.girardoarchive.com/item/en/1/767994/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992
https://www.girardoarchive.com/item/en/1/767993/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992
https://www.girardoarchive.com/item/en/1/811710/Rally%20Montecarlo%20Monte%20Carlo%20%28MC%29%2023-28%2001%201992
https://www.gettyimages.ie/detail/news-photo/french-rally-driver-didier-auriol-answers-journalists-on-news-photo/2180854619

The faceted housing, lower bevel, light finish and dark glass surround
follow close-ups of another Group A Integrale. The two attachment points
follow the description of a Scara73 reproduction.
https://www.lmpcars.com/image/img_0506.jpg
https://www.lmpcars.com/image/img_0537.jpg
https://www.scara73.com/shop/lancia/delta/exterior-styling/delta-specchietti-gr-a/

The rearview mirror draws on a diagram and photographs of production
Delta part 176299180 and the cockpit of another Group A car. The main
bracket attaches to the roof. A spring strip rests against a rubber pad
by the windshield.
https://www.agearicambi.it/agea_foto/foto/176299180.jpg
https://www.agearicambi.it/dettart.jsp?idart=1045
https://www.lmpcars.com/image/img_0515.jpg

No dimensioned drawing of the mirrors on No. 4 was available. Their
cross sections, angles, dimensions, finish, fasteners and dimming lever
are estimates.

Paint and wear
--------------

The shade of white and the signs of use are artistic choices. The model
has four shallow dents, 2.6 to 3.6 mm deep, on the side panels, door and
hood. Color and roughness maps add local scuffs and small stone chips.
The damage is fictional.

Body and engine bay references
------------------------------

Four-view drawing of the Evoluzione
https://getoutlines.com/blueprints/car/lancia/lancia-delta-hf-integrale-evoluzione.gif

Body drawing with a plan view
https://getoutlines.com/blueprints/car/lancia/lancia-delta-integrale-evo-1991.gif

1991 Delta HF Integrale body manual, reference dimensions on PDF page 21
https://www.avtoitalia.ru/katalog/Lancia%20delta/Vol%202/12%20-%20Evo%201%20Bodywork.pdf#page=21

Group A engine bay, LMP Cars
https://www.lmpcars.com/2010/04/24/lancia-delta-integrale-gra/
https://www.lmpcars.com/image/img_0609.jpg

Headlights, grille and front fender of a road-going Martini 5, Sports Purpose
https://www.sports-purpose.com/cars-for-sale/1992-lacia-delta-integrale-evo-martini-5-6
https://cdn.prod.website-files.com/6135eb06d089204de53703d4/615718b80f93e259b6a55ccf_5cd1885230cb091b3e78a1f5_01-for-sale-1992-Lacia-Delta-Integrale-EVO-Martini-5-bicester-heritage-oxfordshire-uk-sports-purpose-porsche-specialists.jpeg

Martini 5 bumper, indicator and wheel arch, Collecting Cars
https://collectingcars.com/for-sale/1992-lancia-delta-hf-integrale-evoluzione-martini-5-1
https://images.collectingcars.com/077277/exterior21.jpg?auto=format%2Ccompress&cs=srgb&fit=clip&q=85&w=2000

This is an artistic reconstruction based on several cars. The engine
bay, interior panels and livery include simplifications.
The crossed red straps over the spare wheel are an artistic choice.
