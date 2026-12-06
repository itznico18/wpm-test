import math
import random
import time

import fenn

app = fenn.Plugin()

# ---------- settings ----------
MODES = ["time", "numbers", "zen", "custom"]
DURS = [15, 30, 60, "custom"]
BACK = ("Backspace", "BackSpace", "Back")

S = 2.6
ADV = 6 * S
LINE_H = 46
LINE = 37
PAD = 8
SHOWN_LINES = 4
STROKE = 1.9

mode = 0
dur_i = 1
custom_secs = 45
custom_text = "the quick brown fox jumps over the lazy dog"

target = ""
typed = ""
start = None
done = False
final = (0, 100)
final_info = {"correct": 0, "wrong": 0, "secs": 0, "best": False}
wpm_hist = []
last_sec = -1
last_key = 0.0

disp_wpm = 0
disp_acc = 100

cx = cy = 0.0
caret_line = -1
caret_vis = True
last_prog = 0.0
last_frame = 0.0
done_time = 0.0
total_keys = 0
wrong_keys = 0
stamps = []
last_disp = 0.0

# ---------- real English word list ----------
WORDS = """
about above accept across act action actually add after again against age ago
air all allow almost alone along already also although always among amount an
and animal another answer any appear apply area arm around arrive art as ask
at away back bad ball bank base basic be bear beat beautiful because become
bed before begin behind believe best better between big bird black blue body
book both box boy break bring build business but buy call camera can car card
care carry case cat catch cause center change check child choose city class
clean clear close cold color come common company complete computer consider
continue control cook cool copy corner cost could country course cover create
cross cry cut dark data day dead deal decide deep develop did die different
difficult direct discover do dog door down draw dream drive drop during each
early earth east easy eat edge effect effort eight either else end energy
enjoy enough enter equal especially even ever every example experience explain
eye face fact fall family far fast father fear feel few field fight figure fill
final find fine finger finish fire first fish five floor fly follow food foot
for force form found four free friend from front full fun game garden general
get girl give glass go goal good great green ground group grow guess
had half hand happen happy hard has have he head hear heart heat heavy help
her here high him his history hit hold home hope horse hospital hot hour house
how however huge human hundred idea if important improve in include increase
indeed information inside instead interest into iron is issue it item its job
join just keep key kid kind king kitchen know land language large last late
later laugh law lead learn least leave left leg less let letter level life light
like line list listen little live local long look lose lot love low machine
main make man manage many map mark market matter may maybe me mean measure
meet member memory mention message middle might mile mind minute miss money
month more morning most mother move much music must my name near necessary
need never new news next nice night no noise none north not note nothing notice
now number object observe of off offer office often oh old on once one only
open or order other our out outside over own page paper parent part party pass
past pay people per perhaps person phone pick picture piece place plan play
point police poor power practice prepare present pretty price print problem
process produce product program project protect prove provide public pull push
put question quick quite race radio raise range rate reach read ready real
reason receive record red remember report rest result return right river road
rock room round rule run safe same save say school science sea search season
second see seem sell send sense sentence separate serious serve service set
seven several she ship short should show side simple since sing single sister
sit six size skill skin sleep slow small smart smile so social society some
someone something sometimes son song soon sort sound south space speak special
speed spend sport stand state stay step still stop story street strong
student study such success summer sun sure system table take talk task teach
team tell ten test than thank that the their them then there these they thing
think third this those though thought thousand three through time tiny to today
together told too tool top town trade train travel tree true try turn two type
under understand unit until up upon use useful user usual value very view visit
voice wait walk wall want war warm was watch water way we wear week weight well
west what when where whether which while white who whole why wide wife will win
wind window wish with without woman wonder word work world worry would write
wrong year yellow yes yesterday yet you young your zero
""".split()


def gen(n):
    if MODES[mode] == "numbers":
        return " ".join(
            "".join(random.choice("0123456789") for _ in range(random.choice([2, 3, 4, 5, 6])))
            for _ in range(n)
        )
    return " ".join(random.choice(WORDS) for _ in range(n))


def clean(t):
    t = "".join(c if (c.isalnum() and c.isascii()) else " " for c in t.lower())
    return " ".join(t.split())


# ---------- stroke font ----------
def arc(x, y, rx, ry, a0, a1, n=16):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((x + rx * math.cos(a), y + ry * math.sin(a)))
    return pts


def ell(x, y, rx, ry):
    return arc(x, y, rx, ry, -90, 270, 18)


G = {}


def g(ch, *strokes):
    G[ch] = [list(s) for s in strokes]


BOWL = ell(3, 7, 2.5, 3)
g("a", BOWL, [(5.5, 4), (5.5, 10)])
g("b", [(0.5, 0), (0.5, 10)], BOWL)
g("c", arc(3, 7, 2.5, 3, -45, -315))
g("d", BOWL, [(5.5, 0), (5.5, 10)])
g("e", [(0.5, 7)] + arc(3, 7, 2.5, 3, 0, -315))
g("f", [(2.5, 10), (2.5, 2.5), (3, 1.2), (4.2, 0.6), (5, 0.6)], [(0.8, 4.5), (4.5, 4.5)])
g("g", BOWL, [(5.5, 4), (5.5, 11), (4.9, 12.6), (3.2, 13), (1.6, 12.7), (0.8, 12)])
g("h", [(0.5, 0), (0.5, 10)], [(0.5, 6.5), (1.3, 4.6), (3, 4), (4.7, 4.6), (5.5, 6.5), (5.5, 10)])
g("i", [(1.5, 4.5), (3, 4.5), (3, 10)], [(1.5, 10), (4.5, 10)], [(3, 1.5), (3, 2.3)])
g("j", [(4, 4.5), (4, 12), (3.4, 13), (2.4, 13.2), (1.2, 12.6)], [(4, 1.5), (4, 2.3)])
g("k", [(0.5, 0), (0.5, 10)], [(5, 4), (0.5, 7.8)], [(2.2, 6.3), (5.3, 10)])
g("l", [(1.5, 0.8), (3, 0.8), (3, 10)], [(1.5, 10), (4.5, 10)])
g("m", [(0.5, 4), (0.5, 10)],
  [(0.5, 5.8), (1.2, 4.3), (2.2, 4.1), (3, 5.2), (3, 10)],
  [(3, 5.2), (3.8, 4.3), (4.8, 4.1), (5.5, 5.4), (5.5, 10)])
g("n", [(0.5, 4), (0.5, 10)], [(0.5, 6.5), (1.3, 4.6), (3, 4), (4.7, 4.6), (5.5, 6.5), (5.5, 10)])
g("o", BOWL)
g("p", [(0.5, 4), (0.5, 13)], BOWL)
g("q", BOWL, [(5.5, 4), (5.5, 13)])
g("r", [(0.5, 4), (0.5, 10)], [(0.5, 6.5), (1.3, 4.8), (2.6, 4.1), (4.5, 4.3)])
g("s", [(5, 4.8), (4.2, 4.1), (2.8, 4), (1.4, 4.3), (0.8, 5.3), (1.2, 6.4), (3, 7), (4.8, 7.6), (5.3, 8.7), (4.7, 9.7), (3.2, 10), (1.6, 9.9), (0.6, 9.2)])
g("t", [(2.5, 1.5), (2.5, 8.8), (3, 9.7), (4.2, 10), (5, 9.8)], [(0.8, 4.3), (5, 4.3)])
g("u", [(0.5, 4), (0.5, 8), (1.2, 9.6), (3, 10), (4.8, 9.6), (5.5, 8)], [(5.5, 4), (5.5, 10)])
g("v", [(0.5, 4), (3, 10), (5.5, 4)])
g("w", [(0.3, 4), (1.7, 10), (3, 5.5), (4.3, 10), (5.7, 4)])
g("x", [(0.8, 4), (5.2, 10)], [(5.2, 4), (0.8, 10)])
g("y", [(0.5, 4), (3, 10)], [(5.5, 4), (3, 10), (1.6, 13)])
g("z", [(0.8, 4), (5.2, 4), (0.8, 10), (5.2, 10)])
g("0", ell(3, 5.2, 2.5, 4.7), [(1.8, 8), (4.2, 2.4)])
g("1", [(1.2, 2.2), (3, 0.6), (3, 10)], [(1.2, 10), (4.8, 10)])
g("2", [(0.8, 2.2), (1.5, 0.9), (3, 0.5), (4.5, 0.9), (5.2, 2.3), (4.6, 4), (0.8, 10), (5.4, 10)])
g("3", [(0.8, 1.2), (2.2, 0.5), (4, 0.7), (5, 2), (4.6, 3.8), (2.6, 4.8), (4.8, 5.6), (5.4, 7.2), (4.8, 9), (3, 10), (1.4, 9.8), (0.6, 8.8)])
g("4", [(4.2, 10), (4.2, 0.5), (0.5, 6.8), (5.6, 6.8)])
g("5", [(5, 0.6), (1.2, 0.6), (0.9, 4.6), (2.4, 4.1), (4, 4.4), (5.3, 5.8), (5.4, 7.6), (4.4, 9.3), (2.8, 10), (1.2, 9.6), (0.6, 8.6)])
g("6", [(4.8, 1.2), (3.4, 0.5), (1.8, 1.2), (0.8, 3.5), (0.5, 6.5), (1, 8.8), (2.2, 9.9), (3.6, 9.9), (4.9, 8.7), (5.3, 7), (4.7, 5.4), (3.4, 4.7), (2, 5), (0.9, 6)])
g("7", [(0.6, 0.6), (5.4, 0.6), (2.4, 10)])
g("8", ell(3, 2.7, 2.1, 2.2), ell(3, 7.4, 2.5, 2.6))
G["9"] = [[(6 - x, 10.5 - y) for x, y in st] for st in G["6"]]
g("_", [(0.5, 11.5), (5.5, 11.5)])


def glyph(ch, x0, y0, color):
    out = []
    for st in G.get(ch, []):
        out.append(fenn.line(
            [(round(x0 + px * S, 1), round(y0 + py * S, 1)) for px, py in st],
            color=color, width=STROKE
        ))
    return out


# ---------- state helpers ----------
def duration():
    d = DURS[dur_i]
    return custom_secs if d == "custom" else d


def timed():
    return MODES[mode] in ("time", "numbers")


def progress_now():
    m = MODES[mode]
    if timed():
        return min(1.0, elapsed() / max(1, duration())) if start else 0.0
    if m == "custom":
        return len(typed) / max(1, len(target))
    return 0.0


def session():
    return start is not None and not done


def editing():
    if start is not None or done:
        return False
    return MODES[mode] == "custom" or (timed() and DURS[dur_i] == "custom")


def new_test():
    global target, typed, start, done, wpm_hist, last_sec, caret_line
    global caret_vis, disp_wpm, disp_acc, stamps, last_disp, total_keys, wrong_keys
    m = MODES[mode]
    target = "" if m == "zen" else (custom_text if m == "custom" else gen(60))
    typed, start, done = "", None, False
    wpm_hist, last_sec, caret_line = [], -1, -1
    caret_vis = True
    disp_wpm, disp_acc = 0, 100
    stamps, last_disp = [], 0.0
    total_keys = wrong_keys = 0


def elapsed():
    return (time.time() - start) if start else 0


def time_left():
    return max(0, duration() - int(elapsed())) if start else duration()


def live_stats():
    if MODES[mode] == "zen" or total_keys == 0:
        acc = 100
    else:
        acc = round(100 * (total_keys - wrong_keys) / total_keys)
    return mt_wpm(), acc


def live_display_wpm(now=None):
    # Use recent keystrokes for the live display, not the whole-test average.
    # This lets WPM climb again quickly when the user resumes typing.
    if now is None:
        now = time.time()

    recent = [(stamp, ok) for stamp, ok in stamps if now - stamp <= 5.0]
    if not recent:
        return 0

    correct = sum(1 for _, ok in recent if ok)
    if correct == 0:
        return 0

    span = max(1.5, min(5.0, now - recent[0][0]))
    return round((correct / 5) / (span / 60))


def mt_wpm():
    if start is None:
        return 0
    e = elapsed()
    if e < 1:
        return 0
    if MODES[mode] == "zen":
        chars = len(typed.replace("\n", ""))
    else:
        tw = typed.split(" ")
        gw = target.split(" ")
        chars = 0
        for i, w in enumerate(tw):
            if i >= len(gw):
                break
            if i < len(tw) - 1:
                if w == gw[i]:
                    chars += len(w) + 1
            elif gw[i].startswith(w):
                chars += len(w)
    return round((chars / 5) / (e / 60))


def acc_label(acc, n):
    return f"{acc}%" if n > 0 else "--"


def best_key():
    return f"{MODES[mode]}-{duration()}"


def best_wpm():
    return app.load("best", {}).get(best_key(), 0)


def finish():
    global done, final, done_time
    done_time = time.time()
    final = live_stats()
    done = True

    final_info.update(
        correct=total_keys - wrong_keys,
        wrong=wrong_keys,
        secs=round(elapsed()),
        best=False
    )

    if timed():
        best = app.load("best", {})
        if final[0] > best.get(best_key(), 0):
            best[best_key()] = final[0]
            app.save("best", best)
            final_info["best"] = True

    hist = app.load("history", [])
    hist.append(final[0])
    app.save("history", hist[-8:])


# ---------- typing canvas ----------
def split_lines(text):
    # Zen supports explicit Enter newlines and automatic line wrapping.
    if MODES[mode] == "zen":
        out = []
        start_i = 0
        i = 0

        while i < len(text):
            if text[i] == "\n":
                out.append((start_i, i))
                start_i = i + 1
                i += 1
                continue

            if i - start_i >= LINE:
                out.append((start_i, i))
                start_i = i

            i += 1

        out.append((start_i, len(text)))
        return out

    # Normal modes: wrap at word boundaries.
    out, st, n = [], 0, 0
    for w in text.split(" "):
        wl = len(w) + 1
        if n + wl > LINE and n > 0:
            out.append((st, st + n))
            st += n
            n = 0
        n += wl
    out.append((st, min(len(text), st + n)))
    return out


def layout():
    zen = MODES[mode] == "zen"
    text = typed if zen else target
    lines = split_lines(text)
    pos = len(typed)

    ci = next(
        (i for i, (a, b) in enumerate(lines) if pos <= b),
        len(lines) - 1
    )

    if zen:
        ci = max(0, min(ci, len(lines) - 1))

    first = max(0, ci - 1)
    return text, lines, first, ci


def caret_target():
    text, lines, first, ci = layout()
    a, b = lines[ci]

    # If the cursor is after an explicit newline, it starts at column zero.
    tx = PAD + max(0, len(typed) - a) * ADV
    ty = (ci - first) * LINE_H + 4

    return tx, ty, ci


def step_caret():
    global cx, cy, caret_line
    tx, ty, ci = caret_target()

    if ci != caret_line:
        cx, cy, caret_line = tx, ty, ci
        return True

    dx, dy = tx - cx, ty - cy
    if abs(dx) < 0.4 and abs(dy) < 0.4:
        if cx != tx or cy != ty:
            cx, cy = tx, ty
            return True
        return False

    cx += dx * 0.45
    cy += dy * 0.45
    return True


def typing_canvas():
    zen = MODES[mode] == "zen"
    text, lines, first, ci = layout()
    pos = len(typed)
    shapes = []

    for r, idx in enumerate(range(first, min(len(lines), first + SHOWN_LINES))):
        a, b = lines[idx]
        y0 = r * LINE_H + 4

        for i in range(a, b):
            ch = text[i]

            if ch == "\n":
                continue

            if zen:
                color = "text"
            elif i < pos:
                ok = typed[i] == ch
                color = "text" if ok else "red"
                if not ok and ch == " ":
                    ch = "_"
            else:
                color = "dim"

            if ch != " ":
                shapes.extend(
                    glyph(ch, PAD + (i - a) * ADV + 0.5, y0, color)
                )

    if caret_vis:
        shapes.append(
            fenn.rect(
                cx - 1.2, cy - 1, 2.4, 10.8 * S + 2,
                fill="accent", radius=1
            )
        )

    return fenn.canvas(SHOWN_LINES * LINE_H + 6, shapes, id="keys", keys=True)


def keys_canvas():
    return fenn.canvas(1, [], id="keys", keys=True)


# ---------- page ----------
def dur_nodes():
    nodes = [
        fenn.chips(
            "dur",
            [f"{d}s" if d != "custom" else "custom" for d in DURS],
            selected=dur_i
        )
    ]

    if DURS[dur_i] == "custom" and not session():
        nodes.append(
            fenn.text_input("secs", value=str(custom_secs), hint="secs, Enter", width=100)
        )

    return nodes


def settings_rows(with_dur=False):
    m = MODES[mode]

    # Only the mode selector is locked during a running test.
    if session():
        rows = [fenn.text(f"Mode: {m}", size="small", color="dim")]
    else:
        rows = [fenn.chips("mode", MODES, selected=mode)]

    if m in ("time", "numbers") and with_dur:
        if session():
            rows.append(fenn.text(f"Duration: {duration()}s", size="small", color="dim"))
        else:
            rows.append(fenn.row(dur_nodes(), gap=8, align="center"))

    elif m == "custom":
        # Keep the actual text input available even while typing.
        rows.append(
            fenn.text_input("ctext", value=custom_text, hint="The quick brown fox jumps over the lazy dog")
        )

    return rows


def result_card(children):
    return fenn.card([fenn.column(children, align="center", gap=2)])


def spark():
    vals = wpm_hist if len(wpm_hist) >= 2 else [0, 0]
    return fenn.sparkline(vals, color="accent", height=30)


def result_card_view():
    wpm, acc = final
    fi = final_info
    n = fi["correct"] + fi["wrong"]

    stats = fenn.grid(3, [
        fenn.column([
            fenn.text(str(wpm), size="huge", color="accent"),
            fenn.text("wpm", size="small", color="dim")
        ], align="center", gap=0),

        fenn.column([
            fenn.ring(acc / 100 if n else 0, label=acc_label(acc, n), size=64, color="accent"),
            fenn.text("accuracy", size="small", color="dim")
        ], align="center", gap=2),

        fenn.column([
            fenn.text(f"{fi['correct']}/{fi['wrong']}", size="huge"),
            fenn.text("hit / miss", size="small", color="dim")
        ], align="center", gap=0),
    ], gap=8)

    return fenn.card([fenn.column([
        stats,
        fenn.text(f"{MODES[mode]}  |  {fi['secs']}s", size="small", color="dim"),
        fenn.button("restart", label="Try again", icon="arrow-clockwise", primary=True),
        keys_canvas(),
    ], align="center", gap=12)], padding=14)


def draw_page():
    if not app.page_open:
        return

    actions = [{"id": "restart", "icon": "arrow-clockwise", "tooltip": "Restart"}]
    m = MODES[mode]

    if done:
        wpm, acc = final
        n_typed = final_info["correct"] + final_info["wrong"]
        clock = "0s" if timed() else f"{final_info['secs']}s"
        prog = 1 if (timed() or m == "custom") else 0

        if final_info["best"]:
            hint = fenn.text("new personal best!", size="small", color="accent", bold=True)
        else:
            recent = " ".join(str(x) for x in app.load("history", [])[-5:])
            hint = fenn.text(
                f"{m}  |  best {best_wpm()} wpm  |  recent {recent}",
                size="small", color="dim"
            )

        middle = result_card_view()

    else:
        wpm, acc = disp_wpm, disp_acc
        n_typed = len(typed)
        clock = f"{time_left()}s" if timed() else f"{int(elapsed())}s"
        prog = progress_now()
        best = best_wpm() if timed() else 0

        if session():
            if m == "zen":
                text = "Esc stops the zen session"
            else:
                text = "Esc stops the test, the words stay"
        else:
            text = {
                "zen": "zen: type freely  |  Enter for a new line  |  Esc to stop",
                "custom": "type your text  |  Esc new words"
            }.get(
                m,
                "Start typing, starts itself.\n Esc to stop session, another esc to renew words"
            )

        if best:
            text += f"  |  best {best} wpm"

        hint_size = "big" if not session() and m in ("time", "numbers") else None
        hint = fenn.text(text, size=hint_size, color="dim")
        middle = fenn.card([typing_canvas()], padding=10)

    # Duration controls are visible only before a test starts.
    # During a test, show the selected duration as plain text.
    duration_display = []
    if timed():
        if session():
            duration_display.append(
                fenn.text(f"{duration()}s", size="small", color="dim")
            )
        else:
            duration_display.extend(dur_nodes())

    app.page(fenn.column(settings_rows() + [
        fenn.row(
            duration_display + [
                fenn.spacer(),
                fenn.text(clock, size="big", color="accent"),
                fenn.text(str(wpm), size="big"),
                fenn.text("wpm", size="small", color="dim"),
                fenn.text(acc_label(acc, n_typed), color="dim"),
            ],
            gap=10, align="center"
        ),
        fenn.progress(min(1, max(0, prog)), color="accent"),
        middle,
        spark(),
        hint,
        fenn.spacer(),
    ], gap=8, justify="start"), actions)


# ---------- tile ----------
def draw_tile():
    size = app.tile_size or "wide"
    running = start is not None and not done
    color = "accent" if (running or done) else None

    if size == "small":
        app.tile(fenn.column([
            fenn.icon("keyboard", size=35, color=color)
        ], align="center", justify="center"))
        return

    if running:
        label = f"{disp_wpm} wpm"
        sub = f"{time_left()}s" if timed() else f"{int(elapsed())}s"
    elif done:
        label, sub = f"{final[0]} wpm", f"{final[1]}% acc"
    else:
        best = best_wpm()
        label = "Test WPM"
        sub = f"best {best}" if best else "tap to start"

    if size == "large":
        app.tile(fenn.column([
            fenn.icon("keyboard", size=40, color=color),
            fenn.text("WPM test", size="big"),
            fenn.text(label, size="title"),
            fenn.text(sub, size="small", color="dim"),
        ], align="center", justify="center", gap=4))
    else:
        app.tile(fenn.row([
            fenn.icon("keyboard", size=27, color=color),
            fenn.text("WPM test", size="title")
        ], align="center", gap=10))

def draw():
    step_caret()
    if app.page_open:
        draw_page()
    else:
        draw_tile()


# ---------- input ----------
def to_char(k):
    if k == "Space":
        return " "
    if k.startswith("Num") and k[-1:].isdigit():
        return k[-1]
    if len(k) == 1 and k.isascii() and (k.isalpha() or k.isdigit()):
        return k.lower()
    return None


def restart():
    new_test()
    draw()


def stop_session():
    global typed, start, done, wpm_hist, last_sec, caret_line, caret_vis
    global disp_wpm, disp_acc, stamps, last_disp, total_keys, wrong_keys

    typed, start, done = "", None, False
    wpm_hist, last_sec, caret_line = [], -1, -1
    caret_vis = True
    disp_wpm, disp_acc = 0, 100
    stamps, last_disp = [], 0.0
    total_keys = wrong_keys = 0
    draw()


def press(k, repeat):
    global typed, start, target, last_key, total_keys, wrong_keys

    if k == "Escape":
        if session():
            stop_session()
        else:
            restart()
        return

    if done:
        if k == "Enter":
            restart()
        return

    # Zen Enter inserts a real line break instead of finishing the session.
    if k == "Enter":
        if MODES[mode] == "zen":
            if start is None:
                start = time.time()
            typed += "\n"
            last_key = time.time()
            draw()
        return

    last_key = time.time()

    if k in BACK:
        if typed:
            typed = typed[:-1]
            if stamps and not (MODES[mode] == "zen" and typed.endswith("\n")):
                stamps.pop()
            draw()
        return

    ch = to_char(k)
    if ch is None or repeat:
        return

    if MODES[mode] != "zen" and len(typed) >= len(target):
        return

    if start is None:
        start = time.time()

    ok = MODES[mode] == "zen" or (
        len(typed) < len(target) and target[len(typed)] == ch
    )

    stamps.append((time.time(), ok))
    total_keys += 1

    if not ok:
        wrong_keys += 1

    typed += ch
    m = MODES[mode]

    if m in ("time", "numbers") and len(typed) > len(target) - 60:
        target += " " + gen(30)

    if m == "custom" and len(typed) >= len(target):
        finish()
    elif timed() and time_left() <= 0:
        finish()

    draw()


@app.on("keys")
def _(event):
    v = event.get("value")
    k = event.get("key")

    if k is None and isinstance(v, dict):
        k = v.get("key")
    if k is None and isinstance(v, str):
        k = v
    if not isinstance(k, str):
        return

    rep = bool(event.get("repeat") or (isinstance(v, dict) and v.get("repeat")))
    press(k, rep)


def chip_index(event, fallback):
    v = event.get("value")
    if isinstance(v, dict):
        return v.get("index", fallback)
    if isinstance(v, int):
        return v
    return fallback


def chip_allowed(new_idx, current):
    if session():
        return False
    if new_idx == current:
        return False
    if done and time.time() - done_time < 0.6:
        return False
    return True


@app.on("mode")
def _(event):
    global mode
    i = max(0, min(len(MODES) - 1, chip_index(event, mode)))
    if not chip_allowed(i, mode):
        return
    mode = i
    restart()


@app.on("dur")
def _(event):
    global dur_i
    i = max(0, min(len(DURS) - 1, chip_index(event, dur_i)))
    if not chip_allowed(i, dur_i):
        return
    dur_i = i
    restart()


@app.on("secs")
def _(event):
    global custom_secs

    if session():
        return

    value = event.get("value", "")

    if isinstance(value, dict):
        value = value.get("value", value.get("text", ""))

    try:
        custom_secs = max(1, min(3600, int(str(value).strip())))
    except (ValueError, TypeError):
        return

    restart()


@app.on("ctext")
def _(event):
    global custom_text

    value = event.get("value", "")

    if isinstance(value, dict):
        value = value.get("value", value.get("text", ""))

    t = clean(str(value))
    if t:
        custom_text = t

    restart()


@app.on("restart")
def _(event):
    restart()


@app.on_message("layout")
def _(msg):
    if msg.get("target") == "tile":
        draw_tile()


# Open the plugin page when its tile is clicked.
# Fenn sends tile_click; app.open_page() asks the host to show the page.
@app.on_message("tile_click")
def _(msg):
    app.open_page()


@app.on_message("page_open")
def _(msg):
    new_test()
    draw()


@app.on_message("page_close")
def _(msg):
    new_test()
    draw_tile()


@app.every(0.04)
def _tick():
    global caret_vis, last_sec, disp_wpm, disp_acc, last_prog, last_frame, last_disp

    if not app.page_open or done or editing():
        return

    if start is None:
        return

    now = time.time()
    changed = step_caret()
    idle = now - last_key
    vis = idle < 0.6 or int(idle * 1.8) % 2 == 0

    if vis != caret_vis:
        caret_vis, changed = vis, True

    # Refresh the live WPM several times per second so idle decay looks smooth.
    if now - last_disp >= 0.12:
        last_disp = now
        actual_wpm = live_display_wpm(now)
        _, current_acc = live_stats()

        # Keep the live pace for 2 seconds without typing, then rapidly
        # decay it to zero over the following 2 seconds. Because the base
        # value comes from recent keystrokes, it rises again as soon as
        # the user resumes typing.
        if idle > 2.0:
            decay = max(0.0, 1.0 - ((idle - 2.0) / 2.0))
            shown_wpm = round(actual_wpm * decay)
        else:
            shown_wpm = actual_wpm

        if shown_wpm != disp_wpm or current_acc != disp_acc:
            disp_wpm, disp_acc = shown_wpm, current_acc
            changed = True

    sec = int(elapsed())
    if sec != last_sec:
        last_sec = sec
        wpm_hist.append(disp_wpm)
        changed = True

    if timed() and time_left() <= 0:
        finish()
        draw()
        return

    p = progress_now()
    if abs(p - last_prog) >= 0.003 and now - last_frame >= 0.08:
        changed = True

    if changed:
        last_prog, last_frame = p, now
        draw_page()


new_test()
draw()
app.run()
