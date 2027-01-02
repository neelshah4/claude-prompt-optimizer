#!/usr/bin/env python3
"""Compare the check results a finished reply claims with what actually ran.

The skill (Eval Contract, "Result lines") closes a finished job with one line per check:
    - Passed: every number matches its source (`34 of 34 matched`)
    - Failed: ...      - Not run: ...      - Still running: ...
The text in backticks is copied from the output of the tool, test or reviewer that decided the
check. This module looks that text up in the record. It never runs anything and never judges
quality; it answers one question: did something produce the result this line reports?

review(entries, final_text) returns a list of problems, one plain sentence each; [] means allow.
Any surprise in the transcript raises, and the caller fails open.
"""
import json
import re

BLOCK = re.compile(r"<optimized_prompt>((?:(?!<optimized_prompt>).)*?)</optimized_prompt>", re.S)
EVAL = re.compile(r"<eval>(.*?)</eval>", re.S)
STATUS = r"pass(?:ed)?|fail(?:ed)?|not run|still running"
LINE = re.compile(r"^[\s>]*(?:[-*\u2022]\s+|\d+[.)]\s+)?(?:[^\w\s*`]{1,2}\s+)?(?:\*\*|__)?(" + STATUS + r")(?:\*\*|__)?\s*:\s*(?:\*\*|__)?\s*(.+)$", re.I)
TALLY = re.compile(r"\b(\d+)\s*(?:/|of|out of)\s*(\d+)\s+(?:eval\s+|of the\s+|of its\s+)?checks?\s+(?:have\s+|all\s+)?pass", re.I)
ALLPASS = re.compile(r"\ball\s+(?:\w+\s+)?checks\s+(?:have\s+)?pass", re.I)
TICK = re.compile(r"`([^`\n]+)`")
NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?")
BAD = re.compile(r"\b[1-9]\d*\s+(?:tests?\s+)?(?:fail(?:ed|ures?|ing)?|errors?)\b(?!\s*[:=]?\s*0\b)|\bFAIL(?:ED)?\b(?!\s*[:=]?\s*0|\s+open)|\bnot ok\b|"
                 r"\b(?:exit(?:ed)?(?:\s+(?:code|status|with))*\s*[:=]?\s*[1-9]\d*)\b|\bTraceback \(most", re.I)
# A failure that the check asked for ("fails on the old version, passes on the new") is not a failed check.
EXPECTED = re.compile(r"\b(?:fail\w*|old|before|planted|original|earlier|previous|baseline)\b", re.I)
BEFORE_AFTER = re.compile(r"(?:fixed|after|new)\b.{0,20}\b\d+ pass\w*,? 0 fail", re.I)
ZERO = re.compile(r"\b(?:0|no|zero)\s+(?:tests?\s+)?(?:fail\w*|errors?)\b", re.I)
ECHO = re.compile(r"^\s*(?:echo|printf)\b[^|;&$`]*(?:(?:;|&&)\s*(?:true|:|(?:echo|printf)\b[^|;&$`]*)\s*)*$")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
FENCE = re.compile(r"^\s*(```|~~~).*?^\s*\1\s*$", re.S | re.M)
BACKGROUND = ("Agent", "Task", "Workflow", "Monitor")


def text_of(content):
    if isinstance(content, str):
        return content
    out = []
    for b in content if isinstance(content, list) else []:
        if isinstance(b, str):
            out.append(b)
        elif isinstance(b, dict) and isinstance(b.get("text"), str):
            out.append(b["text"])
    return "\n".join(out)


def norm(s):
    s = ANSI.sub("", s).replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2013", "-").replace("\u2212", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


NONHUMAN = ("<task-notification", "[SYSTEM", "[Subagent", "Another Claude session", "<agent-message", "<scheduled-task",
            "This session is being continued", "<side-sessions", "<ci-monitor", "<local-command", "<system-reminder",
            "<cross-session", "Background (from", "[prompt-optimizer]", "Stop hook feedback", "Base directory for this skill")


def typed(entry):
    """A message the user typed, rather than a tool result or something the harness wrote."""
    if not isinstance(entry, dict) or entry.get("type") != "user" or entry.get("isMeta") or entry.get("sourceToolUseID"):
        return False
    t = text_of((entry.get("message") or {}).get("content")).strip()
    return bool(t) and not t.startswith(NONHUMAN)


def is_filed(key, value):
    """A file or command that writes the instructions, not a document that contains a sample of them."""
    at = value.find("<optimized_prompt>") if isinstance(value, str) else -1
    return -1 < at < 400 and (key == "command" or not value[:at].strip() or value.lstrip().startswith("#"))


def blocks_in(entry):
    """Every optimized_prompt block the assistant wrote here: in the reply, or in a file or command."""
    found = []
    c = (entry.get("message") or {}).get("content")
    for b in ([{"type": "text", "text": c}] if isinstance(c, str) else c or []):
        if not isinstance(b, dict):
            continue
        if b.get("type") == "text":
            found += BLOCK.findall(b.get("text") or "")
        elif b.get("type") == "tool_use":
            for k, v in (b.get("input") or {}).items():
                if is_filed(k, v):
                    found += BLOCK.findall(v)[:1]
    return [x for x in found if "<role>" in x]


def count_checks(ev):
    nums = [int(n) for n in re.findall(r"(?:^|[\s(;])\(?([1-9])[.)]\s", ev)]
    last = 0
    for n in nums:  # 1, 2, 3 in order; a stray "spec 7." is not a check
        last += n == last + 1
    if last:
        return last
    return max(1, len(re.findall(r"\bjudge:", ev, re.I)), len(re.findall(r"\bcheck:", ev, re.I)))


# A shell command that writes, moves, sends, installs or runs a program; anything else (ls, grep, wc, date) only looks.
WORK = re.compile(r"(?<![0-9&>=-])>{1,2}\s*(?!/dev/null|[&>(])\S|\b(?:tee|mv|cp|rm|touch|chmod|patch|make|pytest|install|rsync|scp)\b"
                  r"|\bsed\s+(?:-\w+\s+)*-i|\bgit\s+(?:add|commit|push|merge|rebase|checkout|tag|reset)\b|\bgh\s+\w+\s+(?:create|edit|merge|upload|delete)\b"
                  r"|\bcurl\b[^|;]{0,500}\s-(?:X|d|F|T)\b|\b(?:python3?|node|bash|sh|Rscript)\s+(?!-)\S", re.I)
WRITES = re.compile(r"\bwrite\w*\(|\.save\w*\(|\.to_\w+\(|open\([^)\n]{0,200}['\"][wa]b?['\"]|\bdump\(")
LOOKING = {"Read", "Grep", "Glob", "LS", "Skill", "ToolSearch", "WebSearch", "WebFetch", "TodoWrite", "TaskCreate", "TaskUpdate",
           "TaskList", "TaskGet", "AskUserQuestion", "ExitPlanMode", "EnterPlanMode"}
MCP_LOOKS = re.compile(r"(?:^|_)(?:search|get|list|read|query|fetch|find|lookup|describe)(?:_|$)", re.I)


def only_looks(name, inp):
    if name == "Bash":
        cmd = str(inp.get("command") or "")[:20000]
        return not (WORK.search(re.sub(r"'[^'\n]*'|\"[^\"\n]*\"", "''", cmd)) or WRITES.search(cmd))
    return name in LOOKING or (str(name).startswith("mcp__") and bool(MCP_LOOKS.search(str(name).split("__")[-1])))


def record_since(entries, start):
    """What ran after the instructions were written: outputs, and whether helpers are still out."""
    cmds, outputs, ran, tools, launched, back = {}, [], [], 0, 0, 0
    for e in entries[start:]:
        if not isinstance(e, dict):
            continue
        c = (e.get("message") or {}).get("content")
        if e.get("type") == "assistant":
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    inp = b.get("input") or {}
                    # Reading, searching and filing the instructions leave a chat answer a chat answer.
                    tools += not any(is_filed(k, v) for k, v in inp.items()) and not only_looks(b.get("name"), inp)
                    cmds[b.get("id")] = str(inp.get("command") or "")
                    ran += [v for k, v in inp.items() if isinstance(v, str) and k in ("command", "file_path", "path", "pattern", "url")]
                    if inp.get("run_in_background") or b.get("name") in BACKGROUND:
                        launched += 1
        elif e.get("type") == "user":
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    if ECHO.match(cmds.get(b.get("tool_use_id"), "")):
                        continue  # a line the model printed itself is not a result
                    outputs.append(text_of(b.get("content")))
            t = text_of(c)
            if "<task-notification>" in t or "[Subagent hand-back]" in t[:600]:
                back += 1
                outputs.append(t)
    return outputs, ran, tools, launched > back


WORDS = dict(zip("two three four five six seven eight nine ten eleven twelve".split(), range(2, 13)))
WORD = re.compile(r"\b(" + "|".join(WORDS) + r")\b", re.I)


def has_number(digits, text):
    return bool(re.search(r"(?<![\d.])" + re.escape(digits) + r"(?!\d)", text.replace(",", "")))


def number_shown(n, quotes, source):
    """The number itself, or the same value as a percentage or in thousands."""
    plain = n.rstrip("%").replace(",", "")
    if has_number(plain, source):
        return True
    for d in re.findall(r"\d[\d,]*\.?\d*", " ".join(quotes)):
        try:
            d, x = float(d.replace(",", "")), float(plain)
        except ValueError:
            continue
        places = len(plain.partition(".")[2])
        if (n.endswith("%") and d <= 1 and round(d * 100, places) == x) or (d >= 1000 and round(d / 1000, places) == x):
            return True
    return False


def name_like(quote):
    """A function, file or variable named in backticks, rather than quoted output."""
    return bool(re.match(r"^(?=.*[A-Za-z])(?=.*[_/(]|.*\.[A-Za-z]{1,5}$)[\w./~-]+(?:\(\))?$", quote.strip()))


def seen(quote, text, squeezed):
    q = norm(quote)
    return q in text or q.replace(" ", "") in squeezed


def specific(quote):
    """Enough to identify an output: eight characters, a word of three letters, or a number of three digits."""
    return len(re.sub(r"\s", "", quote)) >= 8 or bool(re.search(r"[^\W\d_]{3}|\d{3}|\d[\d.,]*\s*(?:/|of)\s*\d", quote))


def review(entries, final_text):
    start, block = -1, ""
    for i, e in enumerate(entries):
        if isinstance(e, dict) and e.get("type") == "assistant":
            b = blocks_in(e)
            if b:
                start, block = i, b[-1]
    if start < 0:
        return []
    m = EVAL.search(block)
    if not m:
        return []
    body = FENCE.sub(" ", BLOCK.sub(" ", final_text or ""))
    lines = [(x.group(1).lower(), x.group(2)) for x in map(LINE.match, body.splitlines()) if x]
    tally = TALLY.search(body)
    claimed_all = bool(ALLPASS.search(body))
    # The job starts at the request, not at the block: a block may be written just before the closeout.
    first = next((i for i in range(start, -1, -1) if typed(entries[i])), start)
    outputs, ran, tools, waiting = record_since(entries, first)
    claims = bool(lines or tally or claimed_all)
    # A later message from the user, or result lines already given, means this block's job was closed before.
    given = sum(1 for e in entries[start:] if isinstance(e, dict) and e.get("type") == "assistant"
                for x in text_of((e.get("message") or {}).get("content")).splitlines() if LINE.match(x) and x not in body)
    closed = given >= count_checks(m.group(1)) or any(typed(e) for e in entries[start + 1:])
    if not claims and (closed or not tools or waiting or "?" in body.strip()[-200:]):
        return []

    problems = []
    need = 0 if closed else count_checks(m.group(1))
    if len(lines) < need and not (waiting and not tally and not claimed_all):
        problems.append("the instructions set %d check%s but the reply gives a result line for %d"
                        % (need, "" if need == 1 else "s", len(lines)))
    record = norm("\n".join(outputs))
    squeezed = record.replace(" ", "")
    commands = norm("\n".join(ran))
    commands_squeezed = commands.replace(" ", "")
    asked = norm(block + " " + " ".join(
        text_of((e.get("message") or {}).get("content")) for e in entries[first:start + 1]
        if isinstance(e, dict) and e.get("type") == "user"))
    passed = 0
    for status, rest in lines:
        if not status.startswith("pass"):
            continue
        passed += 1
        label = re.sub(r"\s+", " ", TICK.sub("", rest)).strip(" ().:-")[:70]
        quotes = [q for q in TICK.findall(rest) if q.strip()]
        if not quotes:
            problems.append('"%s" is marked passed with no output quoted' % label)
            continue
        # Every quote must be output; a file or command named in backticks may come from a command instead.
        missing = [q for q in quotes if not seen(q, record, squeezed)]
        unfound = [q for q in missing if not seen(q, commands, commands_squeezed) and not name_like(q)]
        if len(missing) == len(quotes) or unfound:
            problems.append('"%s" quotes `%s`, which no tool or reviewer returned' % (label, (unfound or missing)[0][:80]))
            continue
        if not any(specific(q) for q in quotes if q not in missing):
            problems.append('"%s" quotes only `%s`, too little to show which check produced it' % (label, quotes[0][:20]))
            continue
        bad = [q for q in quotes if BAD.search(ZERO.sub("", q))]
        plain_rest = TICK.sub(" ", rest)
        meant = (re.search(r"\bfail\w*\b.{0,60}\b(?:old|before|unfixed|planted|original|previous|broken)\b", plain_rest, re.I)
                 or re.search(r"\b(?:old|unfixed|planted|original|previous|broken)\b.{0,60}\bfail", plain_rest, re.I)
                 or re.search(r"\bcatch\w*\b.{0,40}\b(?:bug|fault|error|mistake|problem)s?\b", plain_rest, re.I)
                 # A check that catches a deliberately wrong copy is meant to show a failure ("catches a version that sorts in place").
                 or re.search(r"\b(?:catches|caught|rejects|rejected)\s+(?:an?|the|every|each)\s+(?:[\w'-]+\s+){0,3}(?:version|copy|variant|stub|change)\b", plain_rest, re.I))
        if bad and not meant and (len(bad) == len(quotes) or not EXPECTED.search(TICK.sub(" ", rest))) and not BEFORE_AFTER.search(bad[0]):
            problems.append('"%s" is marked passed but the quoted output shows a failure' % label)
            continue
        # A number in the sentence must be in the quote or in what was asked.
        source = norm(" ".join(quotes)) + " " + asked + " " + commands
        plain = TICK.sub(" ", rest)
        wrong = next((n for n in NUM.findall(plain) if not number_shown(n, quotes, source)), None)
        if wrong is None:
            wrong = next((w for w in WORD.findall(plain) if WORDS[w.lower()] != len(quotes)
                          and not re.search(r"\b" + w + r"\b", source, re.I) and not has_number(str(WORDS[w.lower()]), source)), None)
        if wrong:
            problems.append('"%s" gives the number %s, which neither its quote nor the request shows' % (label, wrong))
    if tally and lines and int(tally.group(2)) == count_checks(m.group(1)) and int(tally.group(1)) > passed:
        problems.append("the reply says %s but only %d line%s marked passed"
                        % (tally.group(0), passed, " is" if passed == 1 else "s are"))
    return problems


def reason(problems):
    return ("Check results do not match what ran: " + "; ".join(problems) + ". Run what is missing, or say so. "
            "Give one line per check, starting Passed:, Failed:, Not run: or Still running:, and after Passed: copy the "
            "deciding output exactly, in backticks. Do not repeat the rest of the reply.")
