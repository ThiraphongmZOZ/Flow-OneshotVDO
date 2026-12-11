# Pre-Export Quality Gate Checklist

Run automated checks with `qa_check.py`, then visually verify every item on `qa_contact_sheet.png`:

## 1. Opening 3 Seconds (Stay to Watch)
- [ ] Zero greeting filler — hook starts cleanly at `0.0s`.
- [ ] Opening shot has strong motion and clear visual curiosity.
- [ ] Hook headline sits cleanly in upper Safe Zone (`Y: 295–480 px`) on 1–2 balanced lines.

## 2. Audio & Pacing (AVD)
- [ ] Natural voiceover (Google Flow `flow_voice_preview` / Gemini TTS / real voice), normalized to `-14 LUFS`.
- [ ] Dead air trimmed cleanly (`<= 0.24s` internal pauses, `0.11s` inter-line gap).
- [ ] BGM stays unobtrusive (`-24 dB`) with no competing vocals; Flow ambient (`-18 dB`) has no accidental double speech.

## 3. Visuals & Safe Zone
- [ ] `static_image_shots: []` — every shot is real moving video (`.mp4`), zero blank white/black frames.
- [ ] Every sampled frame matches the spoken narration (no unrelated talking heads or stray logos).
- [ ] Thai/Unicode vowels and tone marks render cleanly without clipping or 3-line orphan words.
- [ ] All subtitles, Hook boxes, and badges remain strictly inside the green Safe Zone frame.

## 4. Compliance & Publishing
- [ ] Third-party demo clips (`yt_clip`) are 3–5s slices, muted 100%, cropped/transformed.
- [ ] `1080×1920`, `H.264`, `yuv420p`, `AAC`, zero watermarks.
- [ ] `publishing_pack.md` generated with tailored YouTube Shorts title, TikTok caption, pinned comment, and AI label reminder.
