"""Claude Code hook: no turn may end while a blocked or skipped step has not been told to the user.

OPEN.md holds one line per step:  - [ ] <keyword> | what | why it stopped | next step | told: no
Stop: every open line with "told: no" must have its keyword in the last reply. If one is missing the turn is sent back
      (at most 3 times in a row, so a fault here cannot lock the session). When the keyword is there, the line gets the time.
UserPromptSubmit: prints the open lines, so each new turn starts with them in view.
Usage: python tools/open_items_hook.py stop|prompt < hook.json      python tools/open_items_hook.py selftest
"""
import json, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.environ.get("OPEN_FILE", os.path.join(ROOT, "OPEN.md"))
LINE = re.compile(r"^- \[ \] ([^|]+)\|(.*)\| *told: *(.+?) *$")


def last_reply(d):
    if d.get("last_assistant_message"):
        return d["last_assistant_message"]
    text = ""
    for l in open(d["transcript_path"], encoding="utf-8"):
        try:
            m = json.loads(l)
        except ValueError:
            continue
        if m.get("type") == "assistant":
            t = "".join(c.get("text", "") for c in m["message"].get("content", []) if c.get("type") == "text")
            text = t or text
    return text


def stop(d):
    lines = open(PATH, encoding="utf-8").read().splitlines() if os.path.exists(PATH) else []
    count = PATH + ".count"; reply = last_reply(d).lower(); missing = []
    for n, l in enumerate(lines):
        m = LINE.match(l)
        if m and m[3] == "no":
            if m[1].strip().lower() in reply:
                lines[n] = l[: l.rindex("told:")] + "told: " + time.strftime("%Y-%m-%d %H:%M")
            else:
                missing.append(f"{m[1].strip()}: {m[2].strip()}")
    if lines:
        open(PATH, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    tries = int(open(count).read()) if os.path.exists(count) else 0
    if missing and tries < 3:
        open(count, "w").write(str(tries + 1))
        return {"decision": "block", "reason": "The user has not been told about these stopped steps. Fix each one now or say it plainly, "
                "using its keyword: " + " ;; ".join(missing)}
    if os.path.exists(count):
        os.remove(count)


def prompt():
    if os.path.exists(PATH):
        o = [l[6:] for l in open(PATH, encoding="utf-8").read().splitlines() if LINE.match(l)]
        if o:
            print("Open steps from OPEN.md, finish these before starting new work:\n" + "\n".join(o))


def selftest():
    global PATH
    import tempfile
    PATH = os.path.join(tempfile.mkdtemp(), "OPEN.md")
    open(PATH, "w").write("# x\n- [ ] second PC | install | refused | retry | told: no\n- [x] done thing | a | b | c | told: no\n")
    assert stop({"last_assistant_message": "All good."})["decision"] == "block"
    assert stop({"last_assistant_message": "The Second PC is still empty."}) is None and "told: 20" in open(PATH).read()
    assert stop({"last_assistant_message": "All good."}) is None                    # told once is enough
    open(PATH, "w").write("- [ ] gpu | a | b | c | told: no\n")
    assert [bool(stop({"last_assistant_message": "x"})) for _ in range(4)] == [True, True, True, False]
    print("open_items_hook selftest ok")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "selftest":
        selftest()
    elif a == "prompt":
        prompt()
    else:
        out = stop(json.load(sys.stdin))
        if out:
            print(json.dumps(out))
