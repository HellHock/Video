# NOTES — The Rice Jar Bet (`studio/` Route)

1. **Route:** `studio/` (Blender Cycles headless on Google Colab GPU for renders; local machine only edits script/code/configs).
2. **Cast (3 puppets max):**
   - `merchant` — ochre apron, calm/deadpan/smug faces, dark cloth cap.
   - `collector` — burgundy coat, gold chain, laughing/smug/shocked faces.
   - `guard` — muted grey-blue tunic, iron helmet, spear prop (drops on `"dropped"`).
3. **Key 3D Props (must never pass through hands/table):**
   - Heavy clay rice jar (~40 lb look, wide belly, rounded rim, rice mound mesh inside).
   - Plain wooden spoon (separate 3D object; parented/aligned to hand on every grab frame).
   - Parchment shop deed (flat plane with painted ink border and wax seal on stone table).
   - Guard's spear (vertical drop pinned to flagstones on impact).
4. **Lighting & World (`studio/world/painted.py`):**
   - Sunlit stone market courtyard (warm afternoon sun key + soft cyan/sky fill via `luz_suave`).
   - Run `checks/ground_colour.py` on test stills: sunlit flagstones must read warm sand/gold, shadows lean violet (never pink/purple wash, never grey).
   - Closed courtyard set (stone arches, grain sacks, awning, hanging scales) so no wall ends in frame.
5. **Framing & Captions:**
   - 1080×1920 vertical, 30 fps. Test at 540×960 first.
   - Bottom fifth (lower 20%) always kept clear for word-by-word captions.
   - Every character's face stays oriented to the camera; full figures ~30–44% height in story/dialogue shots.
6. **Motion & Checks (before final 1080p render):**
   - Camera never stops dead and never shakes — one smooth bell per move.
   - Run `checks/pass_through.py`, `checks/held_pose.py`, `checks/ground_colour.py`, `checks/side_by_side.py`, `checks/smooth_camera.py`, and `checks/still_frame.py`.
7. **Audio:**
   - Keep natural voice pacing (~150–170 WPM); speed-up <= 3%.
   - Pin SFX (~3/s): spoon shove rustle, collector laugh, deed slide, 3 crisp clay-on-stone thuds, spear clatter, subtle rope/grain creak.
   - Background music ~20 LU under voice.
