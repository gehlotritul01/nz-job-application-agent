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


def test_blockers_from_real_ad_wording():
    assert run("15 hours per week. We can only consider applicants who are citizens or residents") == "rejected"
    assert run("15 hours per week. At least 3+ years full stack web development experience") == "check"
    p = Profile(skills=[], cities=["Wellington"])
    job = Job("Developer", "Acme", "15 hours per week, office based", location="Christchurch")
    assert check(job, p, TODAY)[0] == "check"


def test_applied_is_kept(tmp_path):
    import tracker
    path, job = tmp_path / "a.csv", Job("Developer", "Acme", "", url="u1")
    tracker.record(path, job, "eligible", [], 0.5)
    tracker.mark_applied(path, "u1", "2027-01-01")
    tracker.record(path, job, "eligible", [], 0.5)
    assert tracker.applied_on(path, "2027-01-01") == 1
