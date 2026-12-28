"""Hard eligibility rules. A job that fails any rule is never drafted."""
import re
from dataclasses import dataclass, field
from datetime import date


@dataclass
class Job:
    title: str
    company: str
    description: str
    location: str = ""
    url: str = ""
    closes: str = ""  # ISO date, optional


@dataclass
class Profile:
    skills: list
    in_new_zealand: bool = False
    max_hours: int = 25
    study_start: str = ""  # ISO date, optional
    cities: list = field(default_factory=list)  # where you can work on site; empty = any
    years_experience: float = 0
    daily_limit: int = 20  # ceiling, never a quota
    extra: dict = field(default_factory=dict)


HOURS = re.compile(r"(\d{1,2})(?:\s*(?:-|to|\u2013)\s*(\d{1,2}))?\s*(?:hours?|hrs?)\s*(?:per|a|each|/)\s*week", re.I)


def weekly_hours(text):
    """Highest weekly hours stated in the ad, or None if it states none."""
    found = [int(b or a) for a, b in HOURS.findall(text)]
    return max(found) if found else None


EXPERIENCE = re.compile(r"(\d{1,2})\s*\+?\s*years?[\u2019']?\s*(?:of\s+)?(?:[\w-]+\s+){0,5}?experience", re.I)
# "citizen or resident" wording that shuts out student visa holders
CITIZENS_ONLY = re.compile(
    r"(must be|only|consider applicants who are)\s+(an?\s+)?(nz |new zealand )?(citizens?|permanent residents?)"
    r"|u\.?s\.? citizen|lawful u\.?s\.?")


def check(job, profile, today=None):
    """Return (verdict, reasons). Verdict is 'eligible', 'check' or 'rejected'."""
    today = today or date.today()
    text = f"{job.title} {job.description}".lower()
    reject, unsure = [], []

    if job.closes and date.fromisoformat(job.closes) < today:
        reject.append("applications closed")

    hours = weekly_hours(job.description)
    if hours is not None and hours > profile.max_hours:
        reject.append(f"{hours} hours a week is over the {profile.max_hours} limit")
    elif hours is None:
        if re.search(r"\bfull[- ]time\b", text):
            reject.append("full-time role")
        else:
            unsure.append("weekly hours not stated")

    if re.search(r"independent contractor|self[- ]employ|invoice us", text):
        reject.append("looks like self-employment")
    if not profile.in_new_zealand and re.search(r"must be (based|located|living) in new zealand|do not apply if you are not in new zealand", text):
        reject.append("applicants must already be in New Zealand")
    if CITIZENS_ONLY.search(text):
        reject.append("citizens or residents only")

    years = [int(y) for y in EXPERIENCE.findall(text)]
    if years and min(years) > profile.years_experience:
        unsure.append(f"asks for {min(years)}+ years of experience")
    if profile.cities and re.search(r"on[- ]?site|office[- ]based|hybrid", text):
        place = f"{job.location} {text}".lower()
        if job.location and not any(c.lower() in place for c in profile.cities):
            unsure.append(f"on-site or hybrid in {job.location}")

    if reject:
        return "rejected", reject
    return ("check", unsure) if unsure else ("eligible", [])
