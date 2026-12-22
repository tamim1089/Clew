"""Recover every image opened during Clew sessions from the session transcripts (base64 inside tool results),
keeping every version in time order, plus an index with the note written right after each look."""
import json, glob, base64, hashlib, os, re, sys
SRC = os.path.expanduser("~/.claude/projects/-home-hex-Clew/**/*.jsonl")   # main sessions and helper agents
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/hex/Clew/results/figures/progress"
os.makedirs(OUT, exist_ok=True)
items = []
for fn in sorted(glob.glob(SRC, recursive=True)):
    who = "agent " + os.path.basename(fn)[6:13] if "/subagents/" in fn else "main"
    uses, rows = {}, [json.loads(l) for l in open(fn) if l.strip().startswith("{")]
    for k, d in enumerate(rows):
        c = (d.get("message") or {}).get("content")
        if not isinstance(c, list): continue
        for b in c:
            if not isinstance(b, dict): continue
            if b.get("type") == "tool_use":
                uses[b.get("id")] = (b.get("input") or {}).get("file_path")
            if b.get("type") == "tool_result" and isinstance(b.get("content"), list):
                for x in b["content"]:
                    if isinstance(x, dict) and x.get("type") == "image" and (x.get("source") or {}).get("type") == "base64" \
                            and "/figures/progress/" not in (uses.get(b.get("tool_use_id")) or ""):   # skip looks at this folder itself
                        note = ""
                        for d2 in rows[k + 1:k + 12]:
                            m = d2.get("message") or {}
                            if m.get("role") == "assistant" and isinstance(m.get("content"), list):
                                t = " ".join(y.get("text", "") for y in m["content"] if isinstance(y, dict) and y.get("type") == "text").strip()
                                if t: note = re.sub(r"\s+", " ", t)[:300]; break
                        items.append((d.get("timestamp", ""), uses.get(b.get("tool_use_id")) or "unknown", x["source"], note, who))
items.sort(key=lambda t: (t[0] == "", t[0]))          # entries without a time are copies carried into a summarised context
seen, uniq = set(), []
for it in items:
    h = hashlib.sha256(it[2]["data"].encode()).hexdigest()
    if h not in seen: seen.add(h); uniq.append(it)
items = uniq
lines = ["# Progress images recovered from the Clew session transcripts", "",
         "Each image is the copy shown in the session when it was opened (the viewer may have downscaled it). Every distinct version is kept, in time order; exact repeats are dropped.", "",
         "| Saved as | Opened at (UTC) | By | Original path | Note written after the look |", "| --- | --- | --- | --- | --- |"]
for i, (ts, path, src, note, who) in enumerate(items, 1):
    ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif"}.get(src.get("media_type"), "png")
    name = f"{i:03d}_{ts[:19].replace(':', '').replace('-', '').replace('T', '-')}_{os.path.splitext(os.path.basename(path))[0]}.{ext}"
    open(os.path.join(OUT, name), "wb").write(base64.b64decode(src["data"]))
    lines.append(f"| {name} | {ts[:19].replace('T', ' ')} | {who} | `{path}` | {note.replace('|', '/')} |")
open(os.path.join(OUT, "INDEX.md"), "w").write("\n".join(lines) + "\n")
print(len(items), "images written to", OUT)
