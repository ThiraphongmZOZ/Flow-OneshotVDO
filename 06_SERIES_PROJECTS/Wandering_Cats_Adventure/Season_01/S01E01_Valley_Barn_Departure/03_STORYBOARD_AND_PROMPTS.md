# S01E01 — 180°-Locked Storyboard, 4-Part Lighting DNA & Google Flow Prompts

**ตอน:** `S01E01_Valley_Barn_Departure` | **อัตราส่วน:** `9:16` Vertical Cinema (`1080x1920`)  
**โมเดลเป้าหมาย:** Google Flow **`Omni 1.2 Flash` (`Frames` Start Frame, `count = 1`)** เพื่อคงหน้าแมวจริง + เป้ + ฟิสิกส์ธรรมชาติระดับหนัง 100%  
**แผนเครดิตประมาณการ:** `4 ซีน x 24 cr = 96 cr` (หรือทดสอบ 5s `15 cr` ถ้ามีตัวเลือก; เช็ค `credit_guard.py` ก่อนเจนทุกช็อต!)

---

## 1. Fixed 4-Part Scene Lighting DNA (ก๊อปวางตรงตัวห้ามเปลี่ยนระหว่างช็อตในซีนเดียวกัน!)

- **Scene A — Interior Barn Lighting (ใช้ตรงตัวใน Shot 1 & Shot 2):**
  > `Warm early morning sunlight streaming diagonally from a high loft window on screen-left, soft golden volumetric dust beams illuminating the weathered wooden floorboards and cat fur, gentle warm floor bounce while the deep barn corners on screen-right remain richly shadowed.`

- **Scene B — Exterior Valley & Forest Edge Lighting (ใช้ตรงตัวใน Shot 3 & Shot 4):**
  > `Crisp golden morning sunlight coming low from screen-left behind the barn roofline, soft warm directional rays rim-lighting the cats' fur and green meadow grass, long natural morning shadows stretching toward screen-right and cool deep shade beneath the tall pine trees.`

---

## 2. 180-Degree Axis & Set Geography Lock

- **Interior Axis (Shots 1–2):**
  - **Screen-Left:** Round-cheeked cool grey-brown taupe shorthair cat (moss-green canvas backpack with dangling silver bowl) facing toward center/screen-right.
  - **Screen-Right:** Fluffy silver-grey longhaired cat with voluminous pale cream-silver lion mane (dark-brown leather satchel backpack with rolled linen map & dangling brass key) facing toward center/screen-left.
- **Exterior Travel Axis (Shots 3–4):**
  - **Screen-Left → Screen-Right:** Small rustic wooden valley barn stands on **screen-left**; both cats walk continuously **left-to-right** along the sunlit dirt meadow trail into the tall mossy pine forest on **screen-right**.
- **Anti-Drift Prompt Rules:**
  - NEVER write internal code-names (`ChubbyTabby`, `SilverLion`, `Muji`, `Leo`) inside image/video prompts.
  - NEVER write `"golden-brown"` for the shorthair cat (strictly `"cool muted greyish-brown taupe British Shorthair, strictly NOT orange"`).
  - NEVER write `"a cameraman holding a handheld camera"`.
  - ALWAYS write `"zero music, zero voiceover, no text, no subtitles"`.

---

## 3. Shot-by-Shot 180°-Locked Storyboard Table (Template 3)

| Shot | Dur (Raw -> Cut) | Size & Lens | Camera Move (Max 2–3 Modifiers) | 180° Axis & Eyeline | Visible Action (1 Beat Only!) | Prop Persistence Carry-Over | Continuity Method | Edit & Audio Bridge |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | 8s → ~7.0s | 50mm MS → MCU | Low floor-level angle, subtle slow optical push-in | Shorthair (L) looks down/R; Silver-mane (R) enters looking down/L | Old small wooden crate tips off low shelf onto floorboards with dust burst; rolled linen map unfurls & tiny brass key rolls to shorthair's paws; silver-mane steps in from right to inspect map | Crate on floor (L), unfurled linen map (center), brass key (beside map) | Keyframe-First (`Frames`) from Clean Barn Plate + Real Cats | Visual+Audio Hook at `0.0s` (`wood thud` + `brass clink`) |
| **2** | 8s → ~7.0s | 50mm Medium Two-Shot | Static tripod floor-level, gentle subtle push-in | Shorthair (L) faces pack; Silver-mane (R) looks down at pack then glances L at Shorthair | Silver-mane pats rolled linen map strapped atop dark-brown leather backpack (brass key dangling on strap), then turns narrowed eyes left as shorthair stuffs a dried fish snack into bulging moss-green canvas backpack with clinking silver bowl | Map + brass key NOW on brown leather pack (R); moss-green pack + silver bowl + dried fish (L) | Keyframe-First (`Frames`) on **exact same Barn Floor Plate** | Cut on Action from S1 look + J-Cut canvas rustle `0.5s` |
| **3** | 8s → ~7.5s | 35mm Wide-Medium Tracking | Low ground-level lateral truck left-to-right | Barn doorway (L) → Pine forest trail (R); both cats walk **L → R** | Wooden barn door stands ajar on screen-left; silver-mane (brown leather backpack + map + key) walks confidently L→R onto sunny valley trail, followed by shorthair (bulging moss-green backpack + silver bowl) who pauses half a second to glance warmly back at the barn then trots to catch up | Exact same 2 backpacks with map, key & clinking bowl; cozy wooden barn behind on L | Keyframe-First (`Frames`) from Clean Valley Barn Exterior Plate | L-Cut morning birds `1.0s` + gentle rhythmic bowl clink |
| **4** | 8s → ~7.0s | 35mm MS → Slow Tilt Down | Subtle forward tracking then smooth deliberate tilt down to earth | Both cats enter from **L → R**, halt at pine signpost (R) looking down | Both backpack-wearing cats step from sunny grass into cool dappled pine forest shade walking L→R, freeze abruptly together with ears perked staring down; camera tilts smoothly down to reveal a huge mysterious muddy paw footprint pressed deep beside the wooden signpost | Exact same 2 backpacks intact; giant muddy footprint planted on forest trail | **Sequential Last-Frame Continuity** (stage S4 Start Frame from S3 trail + exact cats/packs) | Cut on Action mid-stride + 0.5s silence beat + J-Cut distant river water `1.5s` (bridges to S01E02!) |

---

## 4. Production-Ready 6-Part English Google Flow Prompts (Copy-Paste Ready)

### Shot 1 — Barn Interior Discovery Hook (`Frames` Start Frame: `s01_start_barn_discovery.jpg`)
> Starting directly from the first frame, exact same two cats and exact same rustic wooden barn interior. Low floor-level 50mm cinema lens with a slow smooth optical push-in. On screen-left, the chubby round-cheeked cool muted greyish-brown taupe British Shorthair tabby cat (strictly NOT orange, thick ringed tail with solid black tip) widens its amber eyes as the small weathered wooden crate tips off the low shelf and lands on the wooden floorboards with a soft puff of golden dust, sending an aged rolled linen map unfurling across the planks and a small antique brass key rolling gently to a stop right in front of the shorthair cat's paws; the shorthair cat taps the brass key curiously with one paw while the fluffy long-haired silver-grey charcoal tabby cat with its huge voluminous pale cream-silver lion mane and sharp yellow-green eyes steps calmly into view from screen-right, leaning down to inspect the unfurled map. Warm early morning sunlight streaming diagonally from a high loft window on screen-left, soft golden volumetric dust beams illuminating the weathered wooden floorboards and cat fur, gentle warm floor bounce while the deep barn corners on screen-right remain richly shadowed. Authentic 24fps live-action film texture, natural fur physics, realistic contact shadows, zero text, zero subtitles. Audio: ONLY realistic wooden crate thud, parchment unfurling rustle, tiny antique brass key clinking on wood planks, soft curious feline meow, and quiet morning barn ambience — zero music, zero voiceover.

### Shot 2 — Barn Floor Backpack Packing Comedy (`Frames` Start Frame: `s02_start_barn_packing.jpg`)
> Starting directly from the first frame, exact same two cats, exact same backpacks, and exact same rustic wooden barn floorboards. Floor-level 50mm prime cinema lens with a very gentle slow push-in. On screen-right, the fluffy silver-grey longhaired cat with its huge pale cream-silver lion mane sits calmly beside its neatly packed dark-brown vintage leather satchel backpack (with the aged rolled linen map tied neatly on top and the small brass key dangling from the side buckle), tapping the map once gently with a paw before turning its narrowed boss-like yellow-green eyes toward screen-left; on screen-left, the chubby round-cheeked cool muted greyish-brown taupe British Shorthair cat (strictly NOT orange) awkwardly pushes a small dried fish snack down into its already bulging moss-green canvas mini backpack using both front paws, making the tiny stainless-steel bowl tied to the side of the green backpack sway and clink lightly, causing the silver-mane cat to blink slowly in dry amusement. Warm early morning sunlight streaming diagonally from a high loft window on screen-left, soft golden volumetric dust beams illuminating the weathered wooden floorboards and cat fur, gentle warm floor bounce while the deep barn corners on screen-right remain richly shadowed. Authentic 24fps live-action cinema realism, real cat anatomy and gravity, zero text, zero subtitles. Audio: ONLY realistic canvas fabric rustling, light dry snack crinkle, tiny stainless-steel bowl clinking lightly, soft cat paws on wood planks, and distant morning birds outside the barn — zero music, zero voiceover.

### Shot 3 — Valley Barn Departure (`Frames` Start Frame: `s03_start_valley_departure.jpg`)
> Starting directly from the first frame, exact same small wooden valley barn on screen-left, exact same two cats wearing their exact backpacks, and exact same sunlit green valley trail leading toward the pine forest on screen-right. Ground-level 35mm cinema lens executing a smooth lateral tracking shot moving left to right. Walking naturally on all fours from screen-left toward screen-right out of the ajar wooden barn doorway onto the sunlit dirt path, the fluffy silver-grey longhaired cat with its huge pale cream-silver lion mane leads calmly forward wearing its dark-brown vintage leather backpack with the rolled linen map tied on top and tiny brass key dangling; walking just behind it, the chubby cool muted greyish-brown taupe British Shorthair cat (strictly NOT orange, black-tipped ringed tail) wears its bulging moss-green canvas backpack with the tiny silver bowl gently swaying at its side. Halfway along the sunny meadow path, the shorthair cat pauses naturally for half a second to glance back over its shoulder toward the cozy little wooden barn on screen-left, then trots eagerly forward left-to-right to catch up with the silver-mane cat heading toward the distant pine woods. Crisp golden morning sunlight coming low from screen-left behind the barn roofline, soft warm directional rays rim-lighting the cats' fur and green meadow grass, long natural morning shadows stretching toward screen-right and cool deep shade beneath the tall pine trees. Authentic 24fps live-action film grain, natural fur swaying in the breeze, grounded paw shadows, zero text, zero subtitles. Audio: ONLY realistic light breeze through valley grass, soft paws walking on gravel dirt, subtle rhythmic gentle clink of the tiny steel bowl on the green backpack, and natural morning mountain birds — zero music, zero voiceover.

### Shot 4 — Forest Edge Entry & Giant Footprint Cliffhanger (`Frames` Start Frame: `s04_start_forest_edge.jpg`)
> Starting directly from the first frame, exact same two cats wearing their exact backpacks stepping onto the mossy pine forest trail. Low-angle 35mm cinema lens with gentle forward tracking followed by a smooth deliberate tilt down to the forest earth. Walking on all fours from screen-left toward screen-right out of the sunlit meadow into the cool dappled shade of tall pine trees beside a weathered wooden trail signpost on screen-right, the fluffy silver-grey longhaired cat (wearing the dark-brown vintage leather backpack with rolled linen map on top and dangling brass key) and the chubby cool muted greyish-brown taupe British Shorthair cat (strictly NOT orange, wearing the bulging moss-green canvas backpack with tiny silver bowl) suddenly halt abruptly side-by-side, ears snapping alertly forward as both cats lower their gaze toward the damp dark earth directly ahead of them; following their eyeline, the camera tilts smoothly downward to reveal a single huge mysterious muddy claw-and-paw footprint pressed deeply into the wet trail dirt right beside the wooden signpost, pointing deeper into the mossy woods. Crisp golden morning sunlight coming low from screen-left piercing between tall pine trunks, soft warm directional rays rim-lighting the cats' fur and moss, long natural morning shadows stretching toward screen-right and cool deep shade beneath the tall pine trees. Authentic 24fps live-action cinema realism, zero text, zero subtitles. Audio: ONLY crunching pine needles stopping abruptly under paws, half a second of tense forest hush, gentle wind rustling high pine branches, soft curious cat sniff, and faint distant sound of rushing river water deeper in the woods — zero music, zero voiceover.

---

## 5. Step 6 — 5-Layer Sound Design & Post-Polish Blueprint (Template 4)

1. **Layer 1 — Room Tone (Continuous Glue):** Warm quiet wooden barn ambience across Shots 1–2 → smooth crossfade into airy mountain valley & pine forest morning wind across Shots 3–4 (zero `-inf dB` dead gaps!).
2. **Layer 2 — Foley (Physical Weight):** Wooden crate thud, parchment unfurl, tiny brass key clink, canvas rustle, soft rhythmic silver bowl clink during walking, pine needle footsteps halting abruptly.
3. **Layer 3 — Ambience (World Outside Frame):** Distant mountain songbirds outside barn (S1–S3) → J-Cut subtle rushing river water in the final 1.5s of Shot 4 (foreshadowing **S01E02: Emerald River**!).
4. **Layer 4 — Natural Cat Vocalizations:** Soft curious meow on key discovery (S1), gentle sniff at the footprint (S4) — zero robotic speech.
5. **Layer 5 — Subtle Adventure Score & Intentional Silence:** Soft acoustic warm guitar/flute adventure motif (`calm` / cozy cinema swell) fading in softly at S2–S3 departure, then **dropping to intentional silence (`-inf` music dip)** the instant both cats halt at the giant footprint in S4!
- **Realism Polish Pipeline (FFmpeg Post-Render):**
  1. Inspect raw clips for stray AI text/artifacts → trim dead heads/tails with **Cut on Action**
  2. **Upscale FIRST** to crisp `1080x1920` (`flags=lanczos`)
  3. Match exposure/warmth across Barn (S1–S2) and Exterior (S3–S4)
  4. Apply gentle cohesive warm film grade (`50–65%` intensity, never crushed)
  5. Apply subtle unifying **35mm Film Grain** (`noise=alls=5:allf=t+u`) + master audio at **`-14 LUFS`**
  6. Run Mandatory **Director's Dual QA**: inspect **`qa_1fps_motion.png`** AND **`qa_cut_boundaries.png`** + `thumbnail.jpg`!
