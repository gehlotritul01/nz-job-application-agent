"""CSV tracker of jobs seen. Keeps your own status edits."""
import csv
import os
from datetime import date

FIELDS = ["url", "title", "company", "location", "verdict", "reasons", "score", "status", "date_found", "date_applied"]


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {row["url"]: row for row in csv.DictReader(f)}


def applied_on(path, day):
    """How many rows were marked applied on a given ISO date."""
    return sum(r["status"] == "applied" and r.get("date_applied") == day for r in load(path).values())


def mark_applied(path, key, day=None):
    rows = load(path)
    rows[key]["status"] = "applied"
    rows[key]["date_applied"] = day or date.today().isoformat()
    save(path, rows)


def save(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows.values())


def record(path, job, verdict, reasons, score):
    rows = load(path)
    key = job.url or f"{job.company}|{job.title}"
    old = rows.get(key, {})
    rows[key] = {
        "url": key,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "verdict": verdict,
        "reasons": "; ".join(reasons),
        "score": f"{score:.2f}",
        "status": old.get("status") or ("to review" if verdict != "rejected" else "skipped"),
        "date_found": old.get("date_found") or date.today().isoformat(),
    }
    rows[key]["date_applied"] = old.get("date_applied", "")
    save(path, rows)
