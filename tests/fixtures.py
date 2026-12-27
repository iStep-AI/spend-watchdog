"""Synthetic log builders for the Spend Watchdog tests and the demo image.

Everything here is invented: no real prompts, paths or ids.
"""
import datetime as dt
import json
import os

BASE = dt.datetime(2026, 12, 20, 14, 0, 0, tzinfo=dt.timezone.utc)
_counter = [0]


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S.000Z")


def uid(prefix):
    _counter[0] += 1
    return "%s%05d" % (prefix, _counter[0])


class Session:
    """Builds one Claude Code style transcript."""

    def __init__(self, sid, model="claude-opus-5-5", start=BASE):
        self.sid, self.model, self.t = sid, model, start
        self.lines = []

    def advance(self, seconds):
        self.t += dt.timedelta(seconds=seconds)

    def turn(self, inp=2, out=100, cw=0, cr=0, tools=(), gap=20, model=None, stream=False):
        """tools: list of (name, input_dict, is_error_or_None)."""
        self.advance(gap)
        mid = uid("msg_")
        content = []
        results = []
        for name, tinput, err in tools:
            tid = uid("toolu_")
            content.append({"type": "tool_use", "id": tid, "name": name, "input": tinput})
            if err is not None:
                results.append((tid, err))
        usage = {"input_tokens": inp, "cache_creation_input_tokens": cw,
                 "cache_read_input_tokens": cr, "output_tokens": out}
        msg = {"id": mid, "model": model or self.model, "role": "assistant", "usage": usage,
               "content": content}
        line = {"type": "assistant", "timestamp": iso(self.t), "sessionId": self.sid, "message": msg,
                "uuid": uid("u"), "requestId": uid("req_")}
        self.lines.append(line)
        if stream:  # same message id repeated while streaming, smaller output first
            early = dict(line)
            early["message"] = dict(msg, usage=dict(usage, output_tokens=1), content=[])
            self.lines.insert(len(self.lines) - 1, early)
        if results:
            self.lines.append({"type": "user", "timestamp": iso(self.t), "sessionId": self.sid,
                               "message": {"role": "user", "content": [
                                   {"type": "tool_result", "tool_use_id": tid, "is_error": err,
                                    "content": "SECRET-TOOL-OUTPUT"} for tid, err in results]}})
        return self

    def write(self, folder, name=None):
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, (name or self.sid) + ".jsonl")
        with open(path, "w") as fh:
            for ln in self.lines:
                fh.write(json.dumps(ln) + "\n")
        return path


def bash(cmd):
    return ("Bash", {"command": cmd, "description": "SECRET-PROMPT-TEXT"}, False)


def ctx_turns(s, n, start_ctx, end_ctx, out=200, tools=()):
    """n turns with context growing linearly; mostly cache reads."""
    for i in range(n):
        ctx = int(start_ctx + (end_ctx - start_ctx) * i / max(1, n - 1))
        s.turn(inp=3, out=out, cw=2000, cr=max(0, ctx - 2003), tools=tools, gap=15)


# ---- one scenario per detector: (true positive session, must-not-flag session)

def loop_tp():
    s = Session("loop-tp-0001")
    s.turn(cw=3000, cr=40000, out=300, tools=[bash("npm test")])
    for _ in range(3):
        s.turn(cw=500, cr=60000, out=200, tools=[bash("npm   test")] )  # whitespace differs, same input
    return s


def loop_ok():
    s = Session("loop-ok-0001")
    for _ in range(2):  # only twice
        s.turn(cr=40000, out=200, tools=[bash("npm test")])
    for f in ("a.py", "b.py", "c.py"):  # same tool, different input
        s.turn(cr=40000, out=200, tools=[("Read", {"file_path": "/x/" + f}, False)])
    for _ in range(5):  # polling tools are ignored
        s.turn(cr=40000, out=50, tools=[("TaskOutput", {"task_id": "t1"}, False)])
    return s


def retry_tp():
    s = Session("retry-tp-0001")
    for _ in range(4):
        s.turn(cr=50000, out=150, tools=[("Bash", {"command": "pytest tests/unit -x"}, True)])
    return s


def retry_ok():
    s = Session("retry-ok-0001")
    s.turn(cr=50000, out=150, tools=[("Bash", {"command": "pytest -x"}, True)])
    s.turn(cr=50000, out=150, tools=[("Bash", {"command": "pytest -x --maxfail=1 tests/a"}, True)])
    s.turn(cr=50000, out=150, tools=[("Bash", {"command": "pytest tests/a"}, False)])
    s.turn(cr=50000, out=150, tools=[("Bash", {"command": "pytest -x"}, True)])  # one lone retry
    return s


def edit(path, old, new):
    return ("Edit", {"file_path": path, "old_string": old, "new_string": new}, False)


def flipflop_tp():
    s = Session("flip-tp-0001")
    for old, new in [("A", "B"), ("B", "A"), ("A", "B"), ("B", "A")]:
        s.turn(cr=60000, out=250, tools=[edit("/proj/app.py", old, new)])
    return s


def flipflop_ok():
    s = Session("flip-ok-0001")
    for i in range(5):
        s.turn(cr=60000, out=250, tools=[edit("/proj/app.py", "line%d" % i, "fixed%d" % i)])
    return s


def cache_tp():
    s = Session("cache-tp-0001")
    for _ in range(6):
        s.turn(inp=2, cw=50000, cr=0, out=200, gap=30)
    return s


def cache_ok():
    s = Session("cache-ok-0001")
    for _ in range(6):                     # long gaps: normal cache expiry
        s.turn(inp=2, cw=50000, cr=0, out=200, gap=900)
    for _ in range(6):                     # healthy: mostly reads
        s.turn(inp=2, cw=3000, cr=90000, out=200, gap=20)
    return s


def small_tp():
    s = Session("small-tp-0001", model="claude-opus-5-5")
    for i in range(14):
        s.turn(cw=1000, cr=80000, out=60, tools=[("Read", {"file_path": "/p/f%d.txt" % i}, False)])
    return s


def small_ok():
    s = Session("small-ok-0001", model="claude-opus-5-5")
    for i in range(14):    # edits are not simple work
        s.turn(cw=1000, cr=80000, out=60, tools=[edit("/p/f%d.py" % i, "a", "b")])
    for i in range(14):    # big outputs are real thinking
        s.turn(cw=1000, cr=80000, out=3000, tools=[("Read", {"file_path": "/q/f%d.txt" % i}, False)])
    h = Session("small-ok-0002", model="claude-haiku-5-5")
    for i in range(14):    # already on the cheap model
        h.turn(cw=1000, cr=80000, out=60, tools=[("Read", {"file_path": "/r/f%d.txt" % i}, False)])
    return s, h


def bloat_tp():
    s = Session("bloat-tp-0001", model="claude-sonnet-5-5")
    ctx_turns(s, 40, 20000, 260000)
    return s


def bloat_ok():
    flat = Session("bloat-ok-0001", model="claude-sonnet-5-5")
    ctx_turns(flat, 40, 50000, 60000)
    small = Session("bloat-ok-0002", model="claude-sonnet-5-5")
    ctx_turns(small, 40, 10000, 40000)       # grows 4x but stays small
    compacted = Session("bloat-ok-0003", model="claude-sonnet-5-5")
    ctx_turns(compacted, 20, 20000, 180000)  # compaction happens, two short segments
    ctx_turns(compacted, 20, 30000, 170000)
    return flat, small, compacted


def runaway_set():
    sessions = []
    for i in range(6):
        s = Session("run-ok-%04d" % i, model="claude-sonnet-5-5")
        for _ in range(5):
            s.turn(cw=1000, cr=20000, out=200)
        sessions.append(s)
    big = Session("run-tp-0001", model="claude-sonnet-5-5")
    for _ in range(260):
        big.turn(cw=2000, cr=150000, out=300, gap=10)
    return sessions, big


def uniform_set():
    out = []
    for i in range(7):
        s = Session("uni-%04d" % i, model="claude-sonnet-5-5")
        for _ in range(8 + i):
            s.turn(cw=1000, cr=20000, out=200)
        out.append(s)
    return out


def codex_file(folder):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "rollout-2026-12-20T14-00-00-abc.jsonl")
    rows = [
        {"timestamp": "2026-12-20T14:00:00.000Z", "type": "session_meta",
         "payload": {"id": "codex-sess-1234", "cwd": "/work/demo-app"}},
        {"timestamp": "2026-12-20T14:00:01.000Z", "type": "turn_context",
         "payload": {"model": "gpt-5-codex", "cwd": "/work/demo-app"}},
        {"timestamp": "2026-12-20T14:00:02.000Z", "type": "response_item",
         "payload": {"type": "function_call", "name": "shell", "call_id": "c1",
                     "arguments": json.dumps({"command": ["ls", "-la"]})}},
        {"timestamp": "2026-12-20T14:00:03.000Z", "type": "event_msg",
         "payload": {"type": "token_count", "info": {
             "total_token_usage": {"total_tokens": 1100},
             "last_token_usage": {"input_tokens": 1000, "cached_input_tokens": 600,
                                  "cache_write_input_tokens": 0, "output_tokens": 100}}}},
        {"timestamp": "2026-12-20T14:00:03.500Z", "type": "event_msg",
         "payload": {"type": "token_count", "info": {
             "total_token_usage": {"total_tokens": 1100},
             "last_token_usage": {"input_tokens": 1000, "cached_input_tokens": 600,
                                  "cache_write_input_tokens": 0, "output_tokens": 100}}}},  # repeat
        {"timestamp": "2026-12-20T14:00:04.000Z", "type": "event_msg",
         "payload": {"type": "token_count", "info": None}},
    ]
    with open(path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return path


def generic_file(folder):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "export.jsonl")
    rows = [
        {"timestamp": "2026-12-20T10:00:00Z", "model": "gpt-4o", "input_tokens": 2000,
         "output_tokens": 500, "tool": "search", "tool_input": {"q": "x"}, "is_error": True,
         "session": "gen-1"},
        {"timestamp": "2026-12-20T10:00:10Z", "model": "gpt-4o", "input_tokens": 2000,
         "output_tokens": 500, "tool": "search", "tool_input": {"q": "x"}, "is_error": True,
         "session": "gen-1"},
        {"timestamp": "2026-12-20T10:00:20Z", "model": "gpt-4o", "input_tokens": 2000,
         "output_tokens": 500, "tool": "search", "tool_input": {"q": "x"}, "is_error": True,
         "session": "gen-1"},
        {"timestamp": "2026-12-20T10:00:30Z", "model": "gpt-4o", "input_tokens": 2000,
         "output_tokens": 500, "tool": "search", "tool_input": {"q": "x"}, "is_error": False,
         "session": "gen-1"},
        {"timestamp": 1797760800, "model": "mystery-model-9", "input_tokens": 10,
         "output_tokens": 5, "session": "gen-2"},
    ]
    with open(path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return path


def build_demo(folder):
    """A realistic-looking synthetic week for the README image."""
    base = BASE
    items = []

    def S(sid, model, day, hour):
        return Session(sid, model, base + dt.timedelta(days=day, hours=hour - 14))

    # ordinary work across the week, in three made-up projects
    projects = {"shop-frontend": 0, "acme-api": 1, "docs-site": 2}
    day_plan = [(-5, "claude-sonnet-5-5"), (-4, "claude-sonnet-5-5"), (-3, "claude-opus-5-5"),
                (-2, "claude-sonnet-5-5"), (-1, "claude-opus-5-5"), (0, "claude-sonnet-5-5")]
    k = 0
    for day, model in day_plan:
        for j in range(3):
            s = S("work%02d%02d-aaaa" % (day + 9, j), model, day, 9 + j * 3)
            for i in range(14 + 3 * j):
                s.turn(inp=3, cw=1500, cr=30000 + i * 2500, out=400,
                       tools=[("Edit" if i % 3 else "Read",
                               {"file_path": "/w/f%d.ts" % i, "old_string": "a%d" % i, "new_string": "b%d" % i}, False)])
            items.append((list(projects)[k % 3], s))
            k += 1
    s = S("a1b2c3d4-loop", "claude-opus-5-5", -1, 10)
    s.turn(cw=4000, cr=50000, out=300, tools=[bash("npm run build")])
    for _ in range(6):
        s.turn(cw=800, cr=300000, out=250, tools=[bash("npm run build")])
    items.append(("shop-frontend", s))
    s = S("e5f6a7b8-retry", "claude-opus-5-5", -2, 15)
    for _ in range(5):
        s.turn(cw=600, cr=300000, out=200, tools=[("Bash", {"command": "pytest tests/test_orders.py"}, True)])
    items.append(("acme-api", s))
    s = S("c9d0e1f2-cache", "claude-sonnet-5-5", -3, 11)
    for _ in range(9):
        s.turn(inp=2, cw=70000, cr=0, out=250, gap=40)
    items.append(("docs-site", s))
    s = S("0a1b2c3d-small", "claude-opus-5-5", -1, 13)
    for i in range(30):
        s.turn(cw=1000, cr=100000, out=70, tools=[("Grep" if i % 2 else "Read", {"pattern": "x%d" % i}, False)])
    items.append(("acme-api", s))
    s = S("4e5f6a7b-flip", "claude-sonnet-5-5", 0, 16)
    for old, new in [("A", "B"), ("B", "A")] * 3:
        s.turn(cw=500, cr=70000, out=300, tools=[edit("/w/theme.css", old, new)])
    items.append(("shop-frontend", s))
    s = S("8c9d0e1f-bloat", "claude-sonnet-5-5", -4, 12)
    ctx_turns(s, 70, 20000, 330000)
    items.append(("acme-api", s))
    for proj, sess in items:
        sess.write(os.path.join(folder, "projects", proj))
    return folder
