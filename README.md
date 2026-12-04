# Agent harnesses

A workspace for tracking the research literature on AI agent harnesses and, later, for designing harnesses from the patterns that research documents.

Planned stages: literature → structured extractions → knowledge graph → learning and comparison views → harness-design GUI → minimal and full code sketches.

## What exists now

| Path | What it is |
|---|---|
| `data/sources/barbaste2026.json` | Structured extraction of Barbaste et al., *Harness Engineering* (arXiv 2609.00006, July 2026). The base: it defines the explorer's frame. |
| `data/sources/registry.json` | Ledger of every source considered: integrated, excluded (with the reason) or queued, plus the search settings. |
| `data/sources/OVERLAY.md` | The format for sources after the base, and what the build checks. |
| `viz/harness-explorer/` | Interactive explorer built from the sources (`index.html` + generated `data.js`). |
| `scripts/build_viz_data.py` | Validates the sources, merges the base and overlays, and writes `viz/harness-explorer/data.js`. `--check` validates only. |
| `.claude/agents/harness-research-curator.md` | Claude Code subagent that brings new research in (see below). |

Open `viz/harness-explorer/index.html` directly in a browser, or serve the folder with `python -m http.server 8765 --directory viz/harness-explorer`.

## Bringing in new research

Later sources are **overlays**: each is a file `data/sources/<id>.json` that adds systems, patterns, evidence that a system uses an existing pattern, findings, lineage, glossary terms and quizzes. The base file is never edited. A finding records its stance toward what is already there (`new`, `supports`, `extends`, `qualifies`, `contradicts`) and which observations, recommendations, patterns or systems it bears on. The build tags every added item with its source, and the explorer shows a badge for it. The explorer also gains a "Later sources" filter on the pattern matrix, a "What later sources add" block in Findings and on each subsystem page, and a source list in the footer. None of these appear until an overlay exists.

The `harness-research-curator` subagent does this work. It reads the queue and any URLs you give it, otherwise searches for work since the last run. It triages each source against inclusion criteria, maps the source's patterns onto the existing catalog before adding new ones, writes the overlay, updates the registry and rebuilds. It doesn't commit, so the diff is yours to review. It handles at most five sources per run unless told otherwise. Ask for it in Claude Code by name, for example: "Use the harness-research-curator agent on https://arxiv.org/abs/…". To queue a paper for later, add `{"url": "…", "note": "…"}` to `queue` in the registry.

## The extraction (not yet a knowledge graph)

The JSON follows the paper's own organization, and every record has a stable id, so a later knowledge-graph step can turn records into nodes and their references into edges without re-reading the paper:

- `subsystems`: the seven canonical subsystems (D1–D7). Each has a role, the problem it solves, minimal and maximal forms, a taxonomy (`spectrum`) placing systems on it, and a per-system comparison table.
- `systems`: 11 corpus harnesses plus Omnigent (meta-harness). Each has facts and a description per subsystem (`d`).
- `patterns`: the 29-pattern catalog (Tables 11–12), with `sub` (subsystem), `era` (April vs new in July) and `uses` (system → variant note).
- `observations` (13), `recommendations` (18), `tradeoffs` (5 axes), `frontier`, `evolution`, `glossary`, `mvh` (the 90-line minimum viable harness).
- `designer`: design dimensions with options mapped to the systems that take them. This seeds the future harness-design GUI.
- `quizzes`: retrieval-practice questions, keyed by explorer view.

Edges already implied by the data: system → implements → pattern; pattern → belongs to → subsystem; recommendation → targets → subsystem; recommendation → cites → system; observation → concerns → subsystem; system → borrowed from → system (`evolution.lineage`). Overlays add finding → {supports, extends, qualifies, contradicts} → observation, recommendation, pattern or finding, and item → asserted by → source, with a locator.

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
