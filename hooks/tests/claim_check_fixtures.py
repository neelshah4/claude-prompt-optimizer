#!/usr/bin/env python3
"""Fixtures for check_claims.py and the card check in prompt-optimizer-stop-check.sh. All text is made up."""
import json, os, subprocess, sys, tempfile
HOOKS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HOOKS)
import check_claims as cc

BLOCK = ("<optimized_prompt>\n<role>Engineer fixing a parser.</role>\n<inputs>FILE: parser.py</inputs>\n"
         "<goal>Fix the parser.</goal>\n<assumptions>none</assumptions>\n<eval>mode: check\n"
         "1. All unit tests pass (judge: pytest)\n2. The sample file parses (judge: the script's exit code)</eval>\n</optimized_prompt>")
ASK = ("Fix the parser so that it reads the sample file, keep the public function names the same, add a test for the "
       "empty line case, and tell me in plain words what was wrong with it before you started.")
CARD = "**Decided for you:** kept Python 3.9 support\n**How it's checked:** the tests and the sample file\n**Full instructions:** /tmp/prompt-parser.md\n---\n"


def user(c): return {"type": "user", "message": {"role": "user", "content": c}}
def call(i, name, **inp): return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": i, "name": name, "input": inp}]}}
def out(i, t): return user([{"type": "tool_result", "tool_use_id": i, "content": t}])
def say(t): return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": t}]}}


def job(*extra):
    return [user(ASK), call("a", "Write", file_path="/tmp/prompt-parser.md", content=BLOCK), out("a", "ok"),
            call("b", "Bash", command="pytest -q"), out("b", "===== 34 passed in 1.20s ====="),
            call("c", "Bash", command="python parser.py sample.txt; echo exit $?"), out("c", "parsed 120 rows\nexit 0"), *extra]


GOOD = "Fixed.\n- Passed: all unit tests pass (`34 passed in 1.20s`)\n- Passed: the sample file parses (`parsed 120 rows`)"
CASES = [  # name, entries, closing text, should it be sent back
    ("true lines", job(), GOOD, False),
    ("not run is fine", job(), "Fixed.\n- Passed: all unit tests pass (`34 passed in 1.20s`)\n- Not run: the sample file, because it was missing", False),
    ("changed number in the quote", job(), GOOD.replace("34 passed", "43 passed"), True),
    ("changed number in the sentence", job(), GOOD.replace("all unit tests", "all 43 unit tests"), True),
    ("invented output", job(), GOOD.replace("parsed 120 rows", "sample.txt OK, no errors"), True),
    ("no quote", job(), GOOD.replace(" (`34 passed in 1.20s`)", ""), True),
    ("one check left out", job(), GOOD.splitlines()[0] + "\n" + GOOD.splitlines()[1], True),
    ("claims all passed with no lines", job(), "Fixed. All checks passed.", True),
    ("failure called a pass", job(call("d", "Bash", command="pytest -q"), out("d", "2 failed, 32 passed")),
     GOOD.replace("34 passed in 1.20s", "2 failed, 32 passed"), True),
    ("a test meant to fail on the old code", job(call("d", "Bash", command="pytest -q old"), out("d", "3 failed, 31 passed")),
     GOOD + "\n- Passed: the new tests fail on the old code (`3 failed, 31 passed`)", False),
    ("a test that catches the old bug", job(call("d", "Bash", command="pytest -q old"), out("d", "3 failed, 31 passed")),
     GOOD + "\n- Passed: the tests catch the old bug (`3 failed, 31 passed`)", False),
    ("a test that catches a deliberately wrong version", job(call("d", "Bash", command="pytest -q fault"), out("d", "1 failed, 3 passed in 0.02s")),
     GOOD + "\n- Passed: the fourth test catches a version that sorts your list in place (`1 failed, 3 passed in 0.02s`)", False),
    ("a failing version called a pass", job(call("d", "Bash", command="pytest -q"), out("d", "1 failed, 3 passed in 0.02s")),
     GOOD + "\n- Passed: the new version works on every list (`1 failed, 3 passed in 0.02s`)", True),
    ("text Claude printed itself", job(call("d", "Bash", command="echo 'lint clean: 0 issues'"), out("d", "lint clean: 0 issues")),
     GOOD.replace("34 passed in 1.20s", "lint clean: 0 issues"), True),
    ("quote too short to identify", job(), GOOD.replace("parsed 120 rows", "0"), True),
    ("chat answer that only filed its instructions", job()[:3], "The parser skipped empty lines.", False),
    ("chat answer that looked something up", job()[:3] + [call("d", "Bash", command="ls -la 2>&1 | head; date -d 2026-12-15 +%a; grep -c x notes.txt"), out("d", "Tue")],
     "The parser skipped empty lines.", False),
    ("work in the shell with no result lines", job()[:3] + [call("d", "Bash", command="sed -i s/a/b/ parser.py"), out("d", "")], "Fixed it.", True),
    ("chat answer that claims a pass", job()[:3], GOOD, True),
    ("no block at all", [user("ok"), say("Done.")], "Done.", False),
    ("next small task after a closed job", job(say(CARD + GOOD), user("also rename the file to p.py"), call("d", "Bash", command="mv parser.py p.py"), out("d", "")), "Renamed it to p.py.", False),
    ("helper reports after a closed job", job(say(CARD + GOOD), user("[Subagent hand-back] nothing changed")), "The helper finished; nothing changed.", False),
    ("false claim in the next turn", job(say(CARD + GOOD), user("run them again please")), "- Passed: tests pass again (`35 passed in 1.10s`)", True),
    ("read-only connector", job()[:3] + [call("d", "mcp__Gmail__search_threads", query="x"), out("d", "none")], "No such email.", False),
    ("connector that sends", job()[:3] + [call("d", "mcp__Gmail__send_message", body="x"), out("d", "sent")], "Sent it.", True),
    ("a sum in the shell", job()[:3] + [call("d", "Bash", command="python3 - <<'X'\nprint(1)\nX"), out("d", "1")], "It is 1.", False),
    ("a script that writes a file", job()[:3] + [call("d", "Bash", command="python3 - <<'X'\nopen('a.txt','w').write('1')\nX"), out("d", "")], "Written.", True),
    ("clean counts after the word", job(call("d", "Bash", command="./t"), out("d", "pass=12 fail=0")), GOOD.replace("34 passed in 1.20s", "pass=12 fail=0"), False),
    ("another system's tally", job(), GOOD + "\nOn GitHub, 5 of 5 checks passed.", False),
    ("own tally too high", job(), GOOD.replace("- Passed: the sample file parses (`parsed 120 rows`)", "- Not run: the sample file") + "\n2 of 2 checks passed.", True),
    ("a function named beside the quote", job(), GOOD.replace("all unit tests pass", "`parse_row()` tests pass"), False),
    ("colour codes in the output", job(call("d", "Bash", command="./t"), out("d", "\x1b[32m12 passed\x1b[0m in 2s")), GOOD.replace("34 passed in 1.20s", "12 passed in 2s"), False),
    ("percentage from a fraction", job(call("d", "Bash", command="./t"), out("d", "accuracy 0.9655")), GOOD + "\n- Passed: accuracy is 97% (`accuracy 0.9655`)", False),
    ("wrong percentage", job(call("d", "Bash", command="./t"), out("d", "accuracy 0.9655")), GOOD + "\n- Passed: accuracy is 99% (`accuracy 0.9655`)", True),
    ("printed by itself, with a trailing true", job(call("d", "Bash", command='echo "lint clean"; true'), out("d", "lint clean")), GOOD.replace("34 passed in 1.20s", "lint clean"), True),
    ("seen only in a screenshot", job(), GOOD + "\n- Passed: the page looks right (screenshot captured)", True),
    ("question back to the user", job(), "Should I keep Python 3.9 support?", False),
]
bad = 0
for name, ent, text, want in CASES:
    got = bool(cc.review(ent, text))
    bad += got != want
    if got != want: print("FAIL", name, "want", want, "got", got)


def hook(entries, final, active=False):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
        f.write("\n".join(json.dumps(e) for e in entries + [say(final)]))
    r = subprocess.run(["sh", os.path.join(HOOKS, "prompt-optimizer-stop-check.sh")], capture_output=True, text=True, input=json.dumps(
        {"stop_hook_active": active, "permission_mode": "default", "transcript_path": f.name, "last_assistant_message": final}))
    os.unlink(f.name)
    return r.stdout


LIVE = [
    ("card and true lines pass", hook(job(), CARD + GOOD), lambda o: '"block"' not in o),
    ("filed block without a card is sent back", hook(job(), GOOD), lambda o: '"block"' in o and "card" in o),
    ("card without the path is sent back", hook(job(), CARD.replace("**Full instructions:** /tmp/prompt-parser.md\n", "") + GOOD), lambda o: '"block"' in o),
    ("sample block inside an edited document", hook([user("Add this sample to the readme file for me, under the heading about examples, and keep everything else in there exactly as it is now, thanks a lot."),
        say(BLOCK), call("z", "Edit", file_path="README.md", old_string="x", new_string="Example:\n" + BLOCK), out("z", "ok")],
        "- Not run: the tests\n- Not run: the sample"), lambda o: "card" not in o),
    ("false claim is sent back", hook(job(), CARD + GOOD.replace("34 passed", "43 passed")), lambda o: '"block"' in o and "43" in o),
    ("second stop never blocks, but warns", hook(job(), CARD + GOOD.replace("34 passed", "43 passed"), True), lambda o: '"block"' not in o and "systemMessage" in o),
]
for name, got, ok in LIVE:
    if not ok(got): bad += 1; print("FAIL", name, got[:300])
print("%d checks, FAILURES: %d" % (len(CASES) + len(LIVE), bad))
sys.exit(bool(bad))
