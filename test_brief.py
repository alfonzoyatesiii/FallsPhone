"""Tests for the checklist and review brief (no Streamlit, no network). Run from the repo root: python3 tests/test_brief.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agent import BANNED, CATEGORY_LABELS  # noqa: E402
from brief import (DOCTOR_REMINDER, FOOTER, HOME_CHECKLIST, brief_body, brief_document, brief_text, build_brief, factor_counts, home_sections, tier)  # noqa: E402

CASES = [{"case_id": "C1", "case_number": "240612345", "tag": "Dizziness or fainting"}]


def make(kind="bedside", **kw):
    base = dict(kind=kind, role="Facility staff", description="Resident fell at night.", headline="Falls on the way to the toilet.",
                shows=["Four fell getting out of bed (C1, C2)."], ticked=["Any dizziness before the fall?"], open_items=["What was underfoot?"],
                notes="Call button was on the rail.", admission_pct=35, base_pct=33, group_label="Falls getting out of bed", cases=CASES, when="2026-12-02 09:00")
    base.update(kw)
    return build_brief(**base)


def test_tier_uses_a_five_point_gap():
    assert tier(0.538, 0.325) == "higher" and tier(0.221, 0.325) == "lower" and tier(0.291, 0.325) == "about the same"


def test_factor_counts_skip_unstated_causes_and_sort():
    rows = factor_counts(["tripped_or_slipped", "dizziness_or_fainting", "tripped_or_slipped", "cause_not_stated"], CATEGORY_LABELS)
    assert rows == [("Tripped or slipped", 2), ("Dizziness or fainting", 1)]


def test_home_sections_put_the_most_mentioned_first():
    s = home_sections(["FELL OUT OF BED AND HIT HEAD", "SLIPPED GETTING OFF THE TOILET", "TRIPPED ON A RUG"])
    assert s[0]["title"] == "Bedroom and bathroom" and s[0]["hits"] == 2
    assert [x["title"] for x in home_sections([])] == [x["title"] for x in HOME_CHECKLIST]  # no mentions: original order


def test_checklist_and_fixed_wording_has_no_advice_words():
    texts = [i for sec in HOME_CHECKLIST for i in sec["items"]] + [DOCTOR_REMINDER, FOOTER]
    assert not [t for t in texts if BANNED.search(t)], [t for t in texts if BANNED.search(t)]


def test_brief_escapes_html_in_every_user_field():
    b = make(description="<script>alert(1)</script>", notes="<img src=x onerror=alert(2)>", ticked=["<b>x</b>"])
    out = brief_body(b) + brief_document(b)
    assert "<script>alert" not in out and "<img src=x" not in out and "<b>x</b>" not in out and "&lt;script&gt;" in out


def test_brief_sections_follow_the_role():
    bedside, home = make("bedside"), make("home", open_items=[])
    assert "Checked at the bedside" in brief_body(bedside) and "Not ticked" in brief_body(bedside) and "Bring to the doctor" not in brief_body(bedside)
    assert "Things to fix at home" in brief_body(home) and DOCTOR_REMINDER in brief_body(home) and "Not ticked" not in brief_body(home)


def test_admission_line_only_when_given():
    assert "admitted to the hospital" in brief_text(make()) and "admitted to the hospital" not in brief_text(make(admission_pct=None))


def test_text_and_html_hold_the_same_facts():
    b = make()
    for needle in ("Resident fell at night.", "Any dizziness before the fall?", "What was underfoot?", "Call button was on the rail.", "240612345", "Not medical advice"):
        assert needle in brief_text(b) and needle in brief_body(b), needle


def test_empty_brief_still_builds():
    b = make(headline="", shows=[], ticked=[], open_items=[], notes="", admission_pct=None, group_label="", cases=[])
    assert "Nothing ticked." in brief_text(b) and "Fall review brief" in brief_document(b)


if __name__ == "__main__":
    failed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print("PASS", name)
            except Exception as e:  # noqa: BLE001
                failed += 1
                print("FAIL", name, type(e).__name__, e)
    sys.exit(1 if failed else 0)


def test_brief_shows_when_it_happened_and_check():
    b = build_brief("home", "Family or caregiver", "Dad tripped on a rug.", "", [], [], [], "", None, None, "", [],
                    happened="Earlier today", checked="everyone seemed okay")
    assert "When it happened" in brief_body(b) and "Earlier today" in brief_body(b) and "everyone seemed okay" in brief_body(b)
    assert "WHEN IT HAPPENED" in brief_text(b)


def test_brief_without_when_still_builds():
    b = build_brief("home", "Family or caregiver", "Dad tripped on a rug.", "", [], [], [], "", None, None, "", [])
    assert "When it happened" not in brief_body(b)


def test_case_codes_are_spelled_out():
    from brief import case_label, case_labels, build_brief, brief_body, brief_text
    assert case_label("C3") == "Case 3"
    assert case_labels("Stairs (C1, C12)") == "Stairs (Case 1, Case 12)"
    b = build_brief("home", "Caregiver", "fell", "h", ["Stairs (C1, C2)"], [], [], "", None, None, "", [{"case_id": "C1", "case_number": "123", "tag": "Stairs"}])
    html, txt = brief_body(b), brief_text(b)
    assert "Case 1 = NEISS record 123" in html and "C1 =" not in html
    assert "Case 1 = NEISS record 123" in txt and "Case 1, Case 2" in txt


def test_every_section_is_its_own_card():
    from brief import build_brief, brief_body, brief_document
    b = build_brief("home", "Home use", "fell", "h", ["x"], ["t"], [], "my note", 50, 33, "Hip", [{"case_id": "C1", "case_number": "1", "tag": "Stairs"}], happened="Earlier today", checked="everyone seemed okay")
    body = brief_body(b)
    assert body.count("class='bsec") >= 9 and "50 in 100" in body
    assert "bsec" in brief_document(b)
