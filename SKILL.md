---
name: english-word-pronouncer
description: >-
  Generate an interactive inline audio pronunciation player (with US/UK real TTS audio,
  slow syllable breakdown, common phrase/full-name reading, alternative pronunciation
  comparison, IPA, and live waveform visualization) plus a concise footnote.
  Trigger whenever the user asks how to pronounce or read an English word, acronym,
  or technical term (e.g., "xxx怎么读", "xxx怎么发音", "要求有发音", "读一下xxx",
  "how to pronounce xxx") or inputs an English word to get clickable audio pronunciation.
metadata:
  version: "1.0.0"
---

# English Word Pronouncer

Turn any English word, acronym, or technical term into a compact, clickable, inline
real-audio pronunciation widget embedded directly in the chat, followed by a brief note.

If the host cannot render agent-embed or lacks write_file, save the HTML locally and return a clickable file link. Do not invent a successful embed.

## Strict Output Format (hosts with agent-embed)

Do **not** write redundant phonetic bullet lists or lengthy explanations **above** the
widget. Once the artifact is created, respond directly with:

```markdown
点击下方按钮即可直接试听真人级发音：

<agent-embed src="file:///<Artifact Directory Path>/<slug>_pronunciation.html"></agent-embed>

**补充说明**：<1–2 句精炼说明：词源/全称、容易读错的点、或社区/官方最通用读法。>
```

> Never add a `height` attribute to `<agent-embed>`.

## Workflow

### 1. Confirm Pronunciation & Plan Clips

For technical terms, acronyms, brand names, or ambiguous words (e.g., `Colab`, `Nginx`,
`Vite`, `Kubernetes`, `SQL`, `GIF`), use `search_web` if needed to confirm the official
and developer-community pronunciations.

Prepare **3 to 5** clips in a JSON config:
- **`us` (required)**: Mainstream US pronunciation (`accent: "us"`), with IPA and brief Chinese phonetic hint in `desc`.
- **`uk` (required)**: Mainstream UK pronunciation (`accent: "uk"`).
- **`slow` (required)**: Slow syllable-by-syllable breakdown (`accent: "us"`, `rate: 130`, comma-separated syllables in `sayText`, e.g., `"Co, lab"`).
- **`full` (optional)**: Full name or common collocation (e.g., `"Google Colab"`).
- **`alt` (optional)**: Secondary / commonly heard alternative pronunciation (e.g., `/kəˈlæb/` for `Colab`).

**TTS Spelling Tip (`sayText`)**:
macOS `say` may spell out unfamiliar acronyms or misread tech terms. Adjust `sayText` to
phonetic English respelling when necessary (e.g., `"Co-lab"` for `Colab`, `"engine-ex"`
for `Nginx`, `"veet"` for `Vite`, `"coo-ber-net-ees"` for `Kubernetes`).

### 2. Generate Audio & Render Widget HTML

From the installed Skill directory, run the helper script [build_pronunciation_widget.py](./scripts/build_pronunciation_widget.py)
with a JSON config written to `<Artifact Directory Path>/scratch/pronounce_cfg.json`:

```bash
python3 ./scripts/build_pronunciation_widget.py \
  --config "<Artifact Directory Path>/scratch/pronounce_cfg.json" \
  --scratch-dir "<Artifact Directory Path>/scratch"
```

Config schema example:

```json
{
  "word": "Colab",
  "sampleRate": 14000,
  "clips": [
    {
      "key": "us",
      "label": "美音",
      "badge": "/ˈkoʊ.læb/",
      "ipa": "/ˈkoʊ.læb/",
      "desc": "美式主流读音 · 重音在第一音节（近似“寇-赖布”）",
      "accent": "us",
      "sayText": "Co-lab",
      "parts": [
        {"text": "Co", "stress": true},
        {"sep": "·"},
        {"text": "lab", "stress": false}
      ]
    },
    {
      "key": "uk",
      "label": "英音",
      "badge": "/ˈkəʊ.læb/",
      "ipa": "/ˈkəʊ.læb/",
      "desc": "英式主流读音 · 双元音 /əʊ/ 圆唇清晰",
      "accent": "uk",
      "sayText": "Co-lab",
      "parts": [
        {"text": "Co", "stress": true},
        {"sep": "·"},
        {"text": "lab", "stress": false}
      ]
    },
    {
      "key": "slow",
      "label": "慢速拆解",
      "badge": "Co · lab",
      "ipa": "/ˈkoʊ/ · /læb/",
      "desc": "慢速逐音节拼读 · Co（长音 O）+ lab（实验室）",
      "accent": "us",
      "sayText": "Co, lab",
      "rate": 130,
      "parts": [
        {"text": "Co", "stress": true},
        {"sep": "·"},
        {"text": "lab", "stress": false}
      ]
    }
  ]
}
```

### 3. Verify Audio Quality (Important for Tech Terms & Acronyms)

Check the JSON summary printed by the script:
- For acronyms, proper nouns, or non-dictionary tech terms, call `read_file` on the
  generated `trim_us.wav` (and `trim_uk.wav` if needed) to listen and verify that the
  spoken audio matches the target pronunciation without clipped initials or letter-by-letter
  spelling. If it sounds off, refine `sayText` or specify an explicit macOS voice in
  `"voice"` and re-run.
- If `htmlBytes` exceeds `44000` bytes (for longer phrases), re-run with
  `"sampleRate": 12000` so the rendered HTML fits comfortably in a single `read_file`.

### 4. Save Artifact via `write_file` & Embed Inline

1. Read `<Artifact Directory Path>/scratch/rendered_widget.html` via `read_file`.
2. Save it to `<Artifact Directory Path>/<slug>_pronunciation.html` using `write_file`
   with `ArtifactMetadata`:
   - `UserFacing: true`
   - `RequestFeedback: false`
   - `Summary`: concise Chinese summary of the word and included pronunciation clips.
3. Reply to the user using the **Strict Output Format** above.
