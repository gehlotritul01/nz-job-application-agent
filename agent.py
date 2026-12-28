"""Usage: python agent.py jobs.json profile.json [--cv cv.txt --letters]"""
import argparse
import json
from datetime import date
from pathlib import Path

from filters import Job, Profile, check
from matcher import cover_letter, keyword_score
import tracker


def main():
    p = argparse.ArgumentParser(description="Filter, rank and track job ads")
    p.add_argument("jobs", nargs="?")
    p.add_argument("profile", nargs="?")
    p.add_argument("--applied", metavar="URL", help="mark a tracked job as applied today")
    p.add_argument("--cv")
    p.add_argument("--letters", action="store_true")
    p.add_argument("--tracker", default="applications.csv")
    a = p.parse_args()

    if a.applied:
        tracker.mark_applied(a.tracker, a.applied)
        return
    if not (a.jobs and a.profile):
        p.error("jobs and profile are required")

    profile = Profile(**json.loads(Path(a.profile).read_text()))
    results = []
    for item in json.loads(Path(a.jobs).read_text()):
        job = Job(**item)
        verdict, reasons = check(job, profile)
        score, hits = keyword_score(job, profile.skills)
        tracker.record(a.tracker, job, verdict, reasons, score)
        results.append((score, verdict, job, reasons, hits))

    rows = tracker.load(a.tracker)
    done = tracker.applied_on(a.tracker, date.today().isoformat())
    results = [r for r in results
               if rows[r[2].url or f"{r[2].company}|{r[2].title}"]["status"] != "applied"]
    eligible = sum(r[1] == "eligible" for r in results)
    print(f"Applied today: {done}/{profile.daily_limit}. Eligible and not yet applied: {eligible}.")

    for n, (score, verdict, job, reasons, hits) in enumerate(sorted(results, key=lambda r: -r[0]), 1):
        print(f"{n}. [{verdict}] {job.title} - {job.company} ({score:.0%}: {', '.join(hits)})")
        if reasons:
            print("   " + "; ".join(reasons))
        if a.letters and a.cv and verdict != "rejected" and hits:
            out = Path(f"letter_{n}.txt")
            out.write_text(cover_letter(job, Path(a.cv).read_text()), encoding="utf-8")
            print(f"   draft letter: {out}")


if __name__ == "__main__":
    main()
