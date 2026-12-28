"""Usage: python agent.py jobs.json profile.json [--cv cv.txt --letters]"""
import argparse
import json
from pathlib import Path

from filters import Job, Profile, check
from matcher import cover_letter, keyword_score
import tracker


def main():
    p = argparse.ArgumentParser(description="Filter, rank and track job ads")
    p.add_argument("jobs")
    p.add_argument("profile")
    p.add_argument("--cv")
    p.add_argument("--letters", action="store_true")
    p.add_argument("--tracker", default="applications.csv")
    a = p.parse_args()

    profile = Profile(**json.loads(Path(a.profile).read_text()))
    results = []
    for item in json.loads(Path(a.jobs).read_text()):
        job = Job(**item)
        verdict, reasons = check(job, profile)
        score, hits = keyword_score(job, profile.skills)
        tracker.record(a.tracker, job, verdict, reasons, score)
        results.append((score, verdict, job, reasons, hits))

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
