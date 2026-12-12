# Google Flow Credit Optimization & Budget Guard (`CREDIT_OPTIMIZATION.md`)

Save **60%–85% of Google Flow credits** per video while preserving crisp 9:16 real moving visuals and natural voiceovers.

---

## 1. Real Google Flow Credit Cost Reference (Configurable in `config.json`)

| Generation Type / Model | Resolution / Duration | Standard / Pro Cost | AI Ultra Cost | Best Use Case |
| :--- | :--- | :---: | :---: | :--- |
| **`Veo 3.1 - Lite`** *(Recommended Default)* | `720p`, `4s / 6s / 8s` (flat) | **10 credits** | **5 credits** | Hook shots, hero visuals, B-Roll scenes. **Always request `8s`** (same 10 cr as 4s!) and slice into **2 shots (`flow_slice`) = 5 cr/shot!** |
| **`Omni 1.2 Flash`** *(Series / Character / Edit)* | `720p`, `<= 10s` | **3 cr / sec** (`5s = 15 cr`, `8s = 24 cr`) | **3 cr / sec** | Only when character continuity (`flow_character`), editing (`flow_edit`), or clip extension (`flow_video`) is strictly required. **NEVER exceed 10s** (`11–15s` charges double: `6 cr/sec`!). |
| **`flow_voice_preview`** *(Natural TTS)* | `audio/wav` per line | **0 credits** | **0 credits** | Natural Thai/English voiceover (Gemini Native TTS) — zero video credit spend! |
| **`flow_slice`** *(Local FFmpeg 2nd Beat)* | Slices an existing `8s` Flow shot | **0 credits** | **0 credits** | Turn 1 eight-second Flow clip into 2 distinct 3.5–4s beats inside the same episode. |
| **`library_clip`** *(Reusable Flow Library)* | `04_SHARED_ASSETS/Flow_Library/` | **0 credits** | **0 credits** | Reuse evergreen generic Flow hooks/B-Roll across episodes (desk stress, glowing tech, phone scroll). |
| **`yt_clip` / `stock_video` / `screen_video`** | Real HD demos & live web capture | **0 credits** | **0 credits** | Product demos, UI tutorials, Fair Use 3–4s clips, real-world proof shots. |

*(Daily Free Allowance context: Google Flow accounts receive 50 non-rollover daily credits — with `eco` mode at 10–20 credits/video, you can produce **2–5 complete videos per day** even on free daily credits alone! Exact numbers are editable in `config.json -> credit_budget`.)*

---

## 2. Four Credit Budget Profiles (`credit_profile`)

| Profile | Default For | Max New Flow Clips / Ep | Max Credits / Ep | Default Model & Rules | Expected Quality |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`zero`** *(ฟรี 0 เครดิต — Zero-Flow)* | ความรู้, ข่าว, กระแส, สุขภาพ, อธิบายเรื่องจริง | **0 clips** | **0 cr** | 100% real HD moving footage (`yt_clip` + `screen_video` + `stock_video` + `library_clip`), zero AI video (`yt_contains_synthetic_media: false`). Mandatory all-shot visual watermark audit (`qa_all_shots.png`). | Authentic documentary/explainer look, **unlimited videos/day at 0 Flow credits**, no AI label required! |
| **`eco`** *(ประหยัดสุด — Hybrid)* | `short_standard`, `tiktok_affiliate` | **2 clips** *(1–2 recommended)* | **25 cr** *(target 10–20 cr)* | `Veo 3.1 - Lite` (`8s`, `720p`, `count: 1`) for **Hook + Hero Reveal** + `flow_slice` (2-for-1) + `yt_clip`/`screen_video`/`stock_video`/`library_clip` (`0 cr`). Max **1 retry** per episode. | High-impact opening + authentic real demos, 100% real moving video, 3×–5× more videos per budget. |
| **`balanced`** *(สมดุลคุณภาพ-งบ)* | High-priority product launches | **3 clips** | **45 cr** *(target 20–35 cr)* | `Veo 3.1 - Lite` (`8s`, `10 cr`) for Hook/B-Roll + up to 1 `Omni 1.2 Flash` (`5s`, `15 cr`) for complex hero motion. `count: 1`. Max **1 retry/shot**. | Extra cinematic motion with predictable per-episode budget. |
| **`series`** *(ซีรีส์หลายซีนต่อเนื่อง)* | `yt_shorts_series` | **5 clips** | **80 cr** *(target 40–70 cr)* | Locked `flow_character` + `Veo 3.1 - Lite` (`8s`) for environment/establishing beats & `Omni 1.2 Flash` (`5s–8s`, NEVER >10s) for character-linked continuity beats. `count: 1`. Max **1 retry/shot**. | Seamless character & lighting continuity across 4–8 scenes without runaway credit burn. |

---

## 3. Seven Non-Negotiable Credit-Saving Laws

1. **Hard-Lock `count: 1` on Every `flow_generate` Call:**
   - `flow_generate` defaults to `count: 2`, which silently **doubles** credit burn! Always pass `count: 1`.
2. **Use `Veo 3.1 - Lite` (`8s`, `720p`) as Default Model — Reserve `Omni 1.2 Flash` Only When Needed:**
   - Requesting `8s` on `Veo 3.1 - Lite` costs the same `10 cr` as `4s` — write a 2-beat motion prompt (e.g., `0–4s` wide reveal → `4–8s` dynamic push-in) and slice the second half in `manifest.json` using `"visual_type": "flow_slice", "source_shot": 1, "clip_start_sec": 4.0`.
3. **Never Trigger the `11–15s` Double-Rate Zone on `Omni 1.2 Flash`:**
   - Keep `Omni 1.2 Flash` duration at **`5s` (15 cr)** or max **`8s` (24 cr)** — never `11s–15s` (which costs `6 cr/sec`).
4. **Spend Flow Credits ONLY on High-ROI Beats (Hook & Hero Reveal):**
   - Viewers decide in the first 3 seconds (Shot 1 Hook) and remember the payoff (Hero Reveal). Use **0-credit real moving video** (`yt_clip`, `screen_video`, `stock_video`, `library_clip`) for product demos, UI walkthroughs, and supporting context — viewers actually trust real product footage MORE than AI renders for demos!
5. **Mandatory Pre-Generate Budget Gate (`credit_guard.py check`):**
   - Run `python "<SCRIPTS>/credit_guard.py" check "<ep_dir>" --workspace "<WS>"` **before** calling `flow_generate`.
   - If exit code is `2` (`BUDGET_EXCEEDED`), automatically optimize `manifest.json` (swap excess `ai_video` shots to `Veo 3.1 - Lite`, `flow_slice`, `yt_clip`, `screen_video`, or `library_clip`) instead of spending extra credits without user approval.
6. **Zero-Credit QA Fixes First + Retry Circuit Breaker:**
   - In Stage 7 QA Loop, fix subtitles, badges, trim windows (`clip_start_sec`), FFmpeg crop/zoom, or swap to a `yt_clip`/`stock_video` FIRST (**0 credits**).
   - Only regenerate a Flow shot if the clip itself is unusable (corrupted/off-topic/garbled), capped strictly at **1 retry** (`max_retries_per_episode` in `eco`).
7. **Build Your Reusable Flow Library (`04_SHARED_ASSETS/Flow_Library/`):**
   - Whenever Flow produces a great generic B-Roll clip (person stressed at desk, smartphone close-up, glowing circuit, modern room), archive it with `credit_guard.py archive-clip` so future episodes reuse it via `"visual_type": "library_clip"` for **0 credits**.
