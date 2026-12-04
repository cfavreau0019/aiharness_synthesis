# Agent harnesses

A workspace for tracking the research literature on AI agent harnesses and, later, for designing harnesses from the patterns that research documents.

Planned stages: literature → structured extractions → knowledge graph → learning and comparison views → harness-design GUI → minimal and full code sketches.

## What exists now

| Path | What it is |
|---|---|
| `data/sources/barbaste2026.json` | Structured extraction of Barbaste et al., *Harness Engineering* (arXiv 2609.00006, July 2026). This is the canonical content. |
| `viz/harness-explorer/` | Interactive explorer built from that extraction (`index.html` + generated `data.js`). |
| `scripts/build_viz_data.py` | Regenerates `viz/harness-explorer/data.js` from the JSON. Run it after editing the extraction. |

Open `viz/harness-explorer/index.html` directly in a browser, or serve the folder with `python -m http.server 8765 --directory viz/harness-explorer`.

## The extraction (not yet a knowledge graph)

The JSON follows the paper's own organization, and every record has a stable id, so a later knowledge-graph step can turn records into nodes and their references into edges without re-reading the paper:

- `subsystems`: the seven canonical subsystems (D1–D7). Each has a role, the problem it solves, minimal and maximal forms, a taxonomy (`spectrum`) placing systems on it, and a per-system comparison table.
- `systems`: 11 corpus harnesses plus Omnigent (meta-harness). Each has facts and a description per subsystem (`d`).
- `patterns`: the 29-pattern catalog (Tables 11–12), with `sub` (subsystem), `era` (April vs new in July) and `uses` (system → variant note).
- `observations` (13), `recommendations` (18), `tradeoffs` (5 axes), `frontier`, `evolution`, `glossary`, `mvh` (the 90-line minimum viable harness).
- `designer`: design dimensions with options mapped to the systems that take them. This seeds the future harness-design GUI.
- `quizzes`: retrieval-practice questions, keyed by explorer view.

Edges already implied by the data: system → implements → pattern; pattern → belongs to → subsystem; recommendation → targets → subsystem; recommendation → cites → system; observation → concerns → subsystem; system → borrowed from → system (`evolution.lineage`).

Caveats carried from the paper: versions, tool counts and line counts are July 2026 pins and go stale fast. SWE-bench figures are self-reported and not comparable across systems. The "problem it solves" fields are paraphrase, not quotation.

## How the explorer teaches

- **Advance organizer.** The anatomy diagram (Agent = Model + Harness, seven subsystems) comes first and stays the frame for every later view.
- **A path that climbs Bloom's levels.** Orient → Dissect → Compare → Generalise → Evaluate → Situate → Create, matching paper §2 → §6–12 → §4–5 → §13 → §13.4/§15 → §14 → §16.
- **Problem first.** Every subsystem and pattern opens with the problem it solves, before the mechanism.
- **Contrasting cases.** Minimal vs maximal forms, side-by-side harness comparison with preset pairs, and a shared/unique pattern breakdown.
- **Predict, then reveal.** Each subsystem asks a question before showing the paper's answer.
- **Retrieval practice.** Each view ends with questions that give immediate feedback; progress shows in the navigation.
- **Segmenting and signalling.** One subsystem at a time, a consistent colour per subsystem everywhere, and detail available on demand.
- **Dual coding.** Each idea gets a drawing (anatomy, spectra, matrix, frontier curve, lineage network) beside its text.
