"""Merge the source extractions and embed them into the explorer as a script file.

The base extraction (data/sources/registry.json -> "base") defines the frame.
Every other integrated source in the registry is an overlay that adds systems,
patterns, pattern uses, findings, lineage, glossary terms and quizzes; see
data/sources/OVERLAY.md. Each added item is tagged with `src` (its source id).

The explorer must open straight from disk (file://), where fetch() of a local
JSON file is blocked, so the merged JSON is wrapped as `window.HARNESS_DATA = {...};`.

Usage:
    python scripts/build_viz_data.py           # validate, merge and write data.js
    python scripts/build_viz_data.py --check   # validate and merge only; write nothing
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "sources"
REGISTRY = SRC_DIR / "registry.json"
OUT = ROOT / "viz" / "harness-explorer" / "data.js"

VIEWS = {"anatomy", "subsystems", "harnesses", "patterns", "findings", "tradeoffs", "evolution", "build"}
STANCES = {"new", "supports", "extends", "qualifies", "contradicts"}
SOURCE_META = ("id", "short", "title", "authors", "year", "date", "venue", "url", "license", "kind", "method", "summary", "relevance")


class Invalid(Exception):
    pass


def load(path: pathlib.Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise Invalid(f"{path.name}: not valid JSON ({e})") from e


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise Invalid(msg)


def merge() -> dict:
    reg = load(REGISTRY)
    entries = [e for e in reg["sources"] if e.get("status") == "integrated"]
    base_id = reg["base"]
    need(entries and entries[0]["id"] == base_id, "registry: the base must be the first integrated source")

    listed = {e["file"] for e in reg["sources"] if e.get("file")}
    on_disk = {p.name for p in SRC_DIR.glob("*.json")} - {REGISTRY.name}
    need(not (on_disk - listed), f"registry: source files not listed: {sorted(on_disk - listed)}")
    for e in entries:
        need((SRC_DIR / e["file"]).exists(), f"registry: {e['id']} points at missing file {e['file']}")

    data = load(SRC_DIR / entries[0]["file"])
    b = data["source"]
    data["sources"] = [{
        "id": b["id"], "short": "Barbaste et al. 2026" if b["id"] == "barbaste2026" else b["id"],
        "title": b["title"], "authors": b["authors"], "year": int(b["submitted"][:4]), "date": b["submitted"],
        "venue": "arXiv", "url": b["url"], "license": b.get("license", ""), "kind": "survey",
        "method": b.get("method", ""), "role": "base",
    }]
    data["findings"] = []

    subs = {s["id"] for s in data["subsystems"]} | {"x"}
    systems = {s["id"]: s for s in data["systems"]}
    patterns = {p["id"]: p for p in data["patterns"]}
    obs = {str(o["n"]) for o in data["observations"]}
    recs = {str(r["n"]) for r in data["recommendations"]}
    findings: dict = {}
    taken = set(systems) | set(patterns)

    for p in data["patterns"]:
        for sid in list(p["uses"]) + p.get("partial", []):
            need(sid in systems, f"base pattern {p['id']} names unknown system {sid}")

    for e in entries[1:]:
        ov = load(SRC_DIR / e["file"])
        s = ov.get("source", {})
        sid = e["id"]
        where = e["file"]
        need(s.get("id") == sid == pathlib.Path(e["file"]).stem, f"{where}: source.id, registry id and file name must all be '{sid}'")
        for k in ("short", "title", "url"):
            need(bool(s.get(k)), f"{where}: source.{k} is required")
        data["sources"].append({k: s[k] for k in SOURCE_META if k in s} | {"role": "overlay"})

        def fresh(i: str, what: str) -> None:
            need(isinstance(i, str) and i and i == i.lower() and " " not in i, f"{where}: {what} id {i!r} must be lowercase kebab-case")
            need(i not in taken, f"{where}: {what} id '{i}' is already used")
            taken.add(i)

        def sys_ok(i: str, ctx: str) -> None:
            need(i in systems, f"{where}: {ctx} names unknown system '{i}'")

        def sub_ok(i: str, ctx: str) -> None:
            need(i in subs, f"{where}: {ctx} names unknown subsystem '{i}'")

        for y in ov.get("systems", []):
            fresh(y.get("id"), "system")
            need(y.get("kind") in {"corpus", "contrast", "meta"}, f"{where}: system {y['id']} kind must be corpus, contrast or meta")
            for k in y.get("d", {}):
                sub_ok(k, f"system {y['id']}.d")
            y = {"vendor": "", "lang": "", "version": "", "scale": "", "tools": "", "provider": "", "sandbox": "",
                 "ui": "", "multi": "", "signature": "", "rationale": "", "d": {}} | y | {"src": sid}
            data["systems"].append(y)
            systems[y["id"]] = y

        for p in ov.get("patterns", []):
            fresh(p.get("id"), "pattern")
            sub_ok(p.get("sub"), f"pattern {p['id']}")
            for k in ("name", "problem", "mechanism"):
                need(bool(p.get(k)), f"{where}: pattern {p['id']} needs {k}")
            for y in list(p.get("uses", {})) + p.get("partial", []):
                sys_ok(y, f"pattern {p['id']}")
            p = {"uses": {}} | p | {"era": "later", "src": sid}
            data["patterns"].append(p)
            patterns[p["id"]] = p

        for u in ov.get("patternUses", []):
            need(u.get("pattern") in patterns, f"{where}: patternUses names unknown pattern '{u.get('pattern')}'")
            sys_ok(u.get("system"), f"patternUses for {u['pattern']}")
            p, y = patterns[u["pattern"]], u["system"]
            if y in p["uses"]:
                p.setdefault("also", []).append({"system": y, "note": u.get("note", ""), "src": sid, "loc": u.get("loc", "")})
            else:
                p["uses"][y] = u.get("note", "")
                p.setdefault("cite", {})[y] = sid
                if u.get("partial"):
                    p.setdefault("partial", []).append(y)

        for f in ov.get("findings", []):
            fresh(f.get("id"), "finding")
            need(f.get("stance") in STANCES, f"{where}: finding {f['id']} stance must be one of {sorted(STANCES)}")
            for k in f.get("subs", []):
                sub_ok(k, f"finding {f['id']}")
            for r in f.get("relates", []):
                t, i = r.get("type"), str(r.get("id"))
                known = {"observation": obs, "recommendation": recs, "pattern": patterns, "system": systems, "finding": findings}.get(t)
                need(known is not None, f"{where}: finding {f['id']} relates to unknown type '{t}'")
                need(i in known, f"{where}: finding {f['id']} relates to unknown {t} '{i}'")
            f = {"subs": [], "relates": []} | f | {"src": sid}
            data["findings"].append(f)
            findings[f["id"]] = f

        for l in ov.get("lineage", []):
            sys_ok(l.get("from"), "lineage")
            sys_ok(l.get("to"), "lineage")
            data["evolution"]["lineage"].append(l | {"src": sid})

        terms = {g["term"].lower() for g in data["glossary"]}
        for g in ov.get("glossary", []):
            need(g.get("term", "").lower() not in terms, f"{where}: glossary term '{g.get('term')}' already defined")
            terms.add(g["term"].lower())
            data["glossary"].append(g | {"src": sid})

        for q in ov.get("quizzes", []):
            need(q.get("view") in VIEWS, f"{where}: quiz view '{q.get('view')}' is not one of {sorted(VIEWS)}")
            need(isinstance(q.get("correct"), int) and 0 <= q["correct"] < len(q.get("options", [])), f"{where}: quiz '{q.get('q', '')[:40]}' has an out-of-range correct index")
            data["quizzes"].append(q | {"src": sid})

    return data


def main() -> None:
    check = "--check" in sys.argv[1:]
    try:
        data = merge()
    except Invalid as e:
        raise SystemExit(f"build failed: {e}")
    n = len(data["sources"]) - 1
    summary = (f"{len(data['sources'])} source(s) ({n} overlay), {len(data['systems'])} systems, "
               f"{len(data['patterns'])} patterns, {len(data['findings'])} later findings")
    if check:
        print("ok: " + summary)
        return
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    body = body.replace("</", "<\\/")  # never close a <script> early
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "// Generated by scripts/build_viz_data.py from data/sources/. Do not edit.\n"
        f"window.HARNESS_DATA = {body};\n",
        encoding="utf-8",
    )
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB): {summary}")


if __name__ == "__main__":
    main()
