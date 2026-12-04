# Overlay format for sources after the base

`barbaste2026.json` is the **base**: it defines the explorer's frame (the seven subsystems, the system corpus, the 29-pattern catalog, the observations and recommendations). Every later source is an **overlay**, a file `data/sources/<id>.json` that adds to the frame without editing the base. `scripts/build_viz_data.py` merges the base and the overlays (in registry order) into `viz/harness-explorer/data.js`. It records on each added item which source it came from, so the explorer can show that and the future knowledge graph can cite it.

The base is never edited to absorb a later source. If a later source disagrees with the base, that goes in `findings` with `stance: "contradicts"` or `"qualifies"`.

## Ids

- The source id is `<first author's surname, lowercase ASCII><year>`, plus a letter suffix if needed (`smith2026b`). It must match the file name and the registry entry.
- New patterns, systems and findings take kebab-case ids that are unique across the base and all overlays. Never rename an id once it is published: the knowledge graph will key on it.
- Subsystem ids are fixed: `loop`, `llm`, `tools`, `memory`, `safety`, `orch`, `ext`, plus `x` for cross-cutting patterns.

## Locators

Every item carries `loc`, which says where in the source the claim comes from (`"§4.2"`, `"Table 3"`, `"p. 12"`, `"Fig. 5"`). For a blog post or docs page, use the heading.

## Shape

Every section is optional except `source`.

```jsonc
{
  "source": {
    "id": "smith2026",
    "short": "Smith et al. 2026",        // shown on badges
    "title": "…",
    "authors": ["…"],
    "year": 2026,
    "date": "2026-09-02",                // submission or publication date
    "venue": "arXiv cs.SE",
    "url": "https://arxiv.org/abs/…",
    "license": "CC BY 4.0",              // or "unknown"; governs how close paraphrase may be
    "kind": "survey | empirical | system | benchmark | position | docs",
    "method": "How the authors know what they claim (source reading, ablation, benchmark, interviews…)",
    "summary": "Two or three sentences, paraphrased.",
    "relevance": "Why this source belongs here, in one sentence."
  },

  // Harnesses not yet in the corpus. Same fields as base systems; unknown facts are "".
  "systems": [
    { "id": "…", "name": "…", "vendor": "…", "lang": "…", "version": "…", "scale": "…",
      "tools": "…", "provider": "…", "sandbox": "…", "ui": "…", "multi": "…",
      "kind": "corpus | contrast | meta", "signature": "…", "rationale": "…",
      "d": { "loop": "…", "llm": "…", "tools": "…", "memory": "…", "safety": "…", "orch": "…", "ext": "…" },
      "loc": "§3" }
  ],

  // Patterns the catalog does not yet have. Check first that it is not an existing pattern renamed.
  "patterns": [
    { "id": "…", "name": "…", "sub": "memory", "problem": "…", "mechanism": "…",
      "uses": { "system-id": "how this system does it" }, "partial": ["system-id"], "loc": "§5.1" }
  ],

  // New evidence that a system uses a pattern already in the catalog (base or overlay).
  "patternUses": [
    { "pattern": "event-sourcing", "system": "new-system-id", "note": "…", "partial": false, "loc": "§4" }
  ],

  // Claims the explorer should teach. stance says how each relates to what is already there.
  "findings": [
    { "id": "…", "title": "One-sentence claim", "text": "Two to four sentences with the evidence.",
      "subs": ["memory"],
      "stance": "new | supports | extends | qualifies | contradicts",
      "relates": [ { "type": "observation | recommendation | pattern | system | finding", "id": "5" } ],
      "loc": "§6" }
  ],

  // Borrowings between harnesses, as in the base's evolution.lineage.
  "lineage": [ { "from": "system-id", "to": "system-id", "what": "…", "loc": "§7" } ],

  "glossary": [ { "term": "…", "def": "…" } ],

  // Retrieval practice. view is one of the explorer's views; correct is a 0-based index.
  "quizzes": [ { "view": "patterns", "q": "…", "options": ["…", "…", "…"], "correct": 0, "why": "…" } ]
}
```

`relates` ids: observations and recommendations use their number as a string (`"5"`); patterns, systems and findings use their id.

## What the build checks

The build fails, and writes nothing, if any of these is wrong:

- an overlay file is not in the registry, or a registry entry points at a missing file;
- `source.id` does not match the file name;
- an id is reused, a subsystem id is unknown, or a system, pattern, observation, recommendation or finding that something refers to does not exist;
- a quiz names an unknown view or its `correct` index is out of range;
- a finding has an unknown `stance`.
