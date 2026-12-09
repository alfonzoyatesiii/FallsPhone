# Checklists and the one-page review brief. Plain Python with no Streamlit, so tests can run without the app.
# Claude helped me write this code (see README for what was AI-assisted and what I checked myself).
import re
from datetime import datetime
from html import escape as esc

# Home-safety checklist: my paraphrase of the CDC's "home fall prevention checklist for older adults" (STEADI).
# Each section has a pattern. The more matched notes mention it, the higher the section is listed.
HOME_CHECKLIST = [
    {"title": "Bedroom and bathroom", "pattern": r"\bbed\b|toilet|bathroom|shower|\btub\b|commode",
     "items": ["The path from the bed to the bathroom is dark",
               "The light near the bed is hard to reach",
               "The tub or shower floor is slippery",
               "Support is needed getting in and out of the tub, or up from the toilet"]},
    {"title": "Floors", "pattern": r"\brugs?\b|carpet|\bcords?\b|\bwires?\b|clutter|furniture|\btrip",
     "items": ["There are throw rugs on the floor",
               "Shoes, papers, books or other objects are on the floor",
               "Cords or wires run across walkways",
               "Furniture has to be walked around in a room"]},
    {"title": "Stairs and steps", "pattern": r"stair|\bsteps?\b|curb|porch",
     "items": ["Objects are left on the stairs",
               "Some steps are broken or uneven",
               "There is no light or light switch at the top and bottom of the stairs",
               "The carpet on the steps is loose or torn",
               "Handrails are loose or broken, or are on only one side"]},
    {"title": "Kitchen", "pattern": r"kitchen|stool|ladder|shelf|shelves|cabinet",
     "items": ["Things used often are kept on high shelves",
               "The step stool is not sturdy"]},
]
DOCTOR_REMINDER = "Talk with a doctor or pharmacist about dizziness, medicines, and vision."
FOOTER = "Not medical advice. Built from public emergency-department notes (U.S. CPSC NEISS, 2024). Tags are a best guess."

TIER_WORDS = {"higher": "higher than", "lower": "lower than", "about the same": "close to"}


def tier(group_rate, overall_rate, gap=0.05):
    """Compare a story group's admission rate with all notes. A gap under 5 points counts as about the same."""
    d = group_rate - overall_rate
    return "higher" if d >= gap else "lower" if d <= -gap else "about the same"


def factor_counts(tags, labels):
    """How many matched notes carry each contributing-factor tag (notes with no stated cause are left out)."""
    counts = {}
    for t in tags:
        if t != "cause_not_stated":
            counts[t] = counts.get(t, 0) + 1
    return [(labels[t], c) for t, c in sorted(counts.items(), key=lambda kv: -kv[1])]


def home_sections(narratives):
    """The home checklist sections ordered by how many matched notes mention each one (ties keep the original order)."""
    scored = []
    for i, sec in enumerate(HOME_CHECKLIST):
        hits = sum(1 for n in narratives if re.search(sec["pattern"], str(n), re.I))
        scored.append((-hits, i, {"title": sec["title"], "items": sec["items"], "hits": hits}))
    return [s for _, _, s in sorted(scored, key=lambda x: (x[0], x[1]))]


def case_label(cid):
    """C1 -> Case 1, so nobody has to guess what the short code means."""
    m = re.fullmatch(r"C(\d+)", str(cid).strip())
    return f"Case {m.group(1)}" if m else str(cid)


def case_labels(text):
    """Swap any C1-style codes inside a sentence for Case 1."""
    return re.sub(r"\bC(\d+)\b", r"Case \1", str(text))


CASE_KEY = "Case 1, Case 2 and so on follow the order of the similar cases on the results screen. The NEISS number is that note's record number in the public data."


def build_brief(kind, role, description, headline, shows, ticked, open_items, notes, admission_pct, base_pct, group_label, cases, when=None, happened="", checked=""):
    """kind is 'bedside' (facility checks) or 'home' (CDC-style home checklist). All text is plain; escaping happens when it is rendered."""
    return {"kind": kind, "role": role, "when": when or datetime.now().strftime("%Y-%m-%d %H:%M"), "description": description[:1200],
            "headline": headline, "shows": [case_labels(s) for s in shows], "ticked": list(ticked), "open": list(open_items), "notes": (notes or "")[:1000].strip(),
            "admission_pct": admission_pct, "base_pct": base_pct, "group": group_label, "cases": list(cases),
            "happened": happened or "", "checked": checked or ""}


def _titles(b):
    if b["kind"] == "bedside":
        return "Checked at the bedside", "Not ticked"
    return "Things to fix at home", "Not ticked"


def brief_body(b):
    """The brief as HTML (every value escaped), one card per section. Used on screen and inside the downloadable page."""
    tick_title, open_title = _titles(b)
    ul = lambda items: "<ul>" + "".join(f"<li>{esc(t)}</li>" for t in items) + "</ul>"
    sec = lambda title, inner, cls="": f"<div class='bsec {cls}'><h4>{title}</h4>{inner}</div>"
    parts = [f"<div class='bsec head'><h2>Fall review brief</h2><p class='meta'>{esc(b['role'])} &middot; prepared {esc(b['when'])} &middot; no names stored</p></div>"]
    if b.get("happened"):
        parts.append(sec("When it happened", f"<p><b>{esc(b['happened'])}</b>" + (f". Checked on them first: {esc(b['checked'])}." if b.get("checked") else "") + "</p>", "first"))
    parts.append(sec("What happened (your words)", f"<p>{esc(b['description'])}</p>"))
    if b["headline"]:
        parts.append(sec("What similar cases show", f"<p><b>{esc(b['headline'])}</b></p>" + (ul(b["shows"]) if b["shows"] else "")))
    parts.append(sec(tick_title, ul(b["ticked"]) if b["ticked"] else "<p class='meta'>Nothing ticked.</p>"))
    if b["open"]:
        parts.append(sec(open_title, ul(b["open"])))
    if b["kind"] == "home":
        parts.append(sec("Bring to the doctor", f"<p>{esc(DOCTOR_REMINDER)}</p>"))
    if b["notes"]:
        parts.append(sec("Your notes", f"<p>{esc(b['notes'])}</p>"))
    if b["admission_pct"] is not None:
        parts.append(sec("How past visits like this ended", f"<p>About {b['admission_pct']} in 100 past visits whose notes read like this ended with the person admitted to the hospital "
                         f"(all notes: {b['base_pct']} in 100). This describes past visits, not this person.</p>"))
    if b["group"]:
        parts.append(sec("Story group", f"<p>{esc(b['group'])}</p>"))
    parts.append(sec("Cases used (NEISS 2024)", "<p class='meta'>" + esc("; ".join(f"{case_label(c['case_id'])} = NEISS record {c['case_number']} ({c['tag']})" for c in b["cases"])) + f"</p><p class='meta'>{esc(CASE_KEY)}</p>", "key"))
    parts.append(f"<p class='meta foot'>{esc(FOOTER)}</p>")
    return "".join(parts)


def brief_document(b):
    """A standalone page the user can save, open, and print or save as PDF."""
    css = ("body{font-family:Arial,Helvetica,sans-serif;color:#14233a;background:#f3f6fb;max-width:680px;margin:32px auto;padding:0 20px;line-height:1.5}"
           ".bsec{background:#fff;border:1.5px solid #c9d3e3;border-radius:14px;padding:10px 16px 12px;margin:0 0 12px;break-inside:avoid}.bsec.first{border-color:#1f4e9c}.bsec.key{background:#e6eefb}"
           "h2{margin:0 0 4px;color:#0b1f3a}h4{margin:18px 0 4px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#475970}"
           "p{margin:4px 0}ul{margin:4px 0;padding-left:20px}.meta{color:#475970;font-size:14px}.foot{border-top:1px solid #d6e0ee;padding-top:10px;margin-top:20px}")
    return f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Fall review brief</title><style>{css}</style></head><body>{brief_body(b)}</body></html>"


def brief_text(b):
    tick_title, open_title = _titles(b)
    lines = ["FALL REVIEW BRIEF", f"{b['role']} - prepared {b['when']} - no names stored", ""]
    if b.get("happened"):
        lines += ["WHEN IT HAPPENED", b["happened"] + (f". Checked on them first: {b['checked']}." if b.get("checked") else ""), ""]
    lines += ["WHAT HAPPENED (YOUR WORDS)", b["description"], ""]
    if b["headline"]:
        lines += ["WHAT SIMILAR CASES SHOW", b["headline"]] + [f"- {t}" for t in b["shows"]] + [""]
    lines += [tick_title.upper()] + ([f"[x] {t}" for t in b["ticked"]] or ["Nothing ticked."]) + [""]
    if b["open"]:
        lines += [open_title.upper()] + [f"[ ] {t}" for t in b["open"]] + [""]
    if b["kind"] == "home":
        lines += ["BRING TO THE DOCTOR", DOCTOR_REMINDER, ""]
    if b["notes"]:
        lines += ["YOUR NOTES", b["notes"], ""]
    if b["admission_pct"] is not None:
        lines += ["HOW PAST VISITS LIKE THIS ENDED",
                  f"About {b['admission_pct']} in 100 past visits whose notes read like this ended with the person admitted to the hospital (all notes: {b['base_pct']} in 100). "
                  "This describes past visits, not this person.", ""]
    if b["group"]:
        lines += ["STORY GROUP", b["group"], ""]
    lines += ["CASES USED (NEISS 2024)"] + [f"{case_label(c['case_id'])} = NEISS record {c['case_number']} ({c['tag']})" for c in b["cases"]] + [CASE_KEY, "", FOOTER]
    return "\n".join(lines)
