from datetime import date

from filters import Job, Profile, check, weekly_hours

P = Profile(skills=["python"])
TODAY = date(2027, 1, 1)


def run(desc, **kw):
    return check(Job("Developer", "Acme", desc, **kw), P, TODAY)[0]


def test_hours():
    assert weekly_hours("15-20 hours per week") == 20
    assert run("15 hours per week") == "eligible"
    assert run("30 hours a week") == "rejected"
    assert run("Flexible role") == "check"


def test_rules():
    assert run("15 hours per week. Must be based in New Zealand") == "rejected"
    assert run("15 hours per week", closes="2026-12-22") == "rejected"
    assert run("Full-time graduate role") == "rejected"
