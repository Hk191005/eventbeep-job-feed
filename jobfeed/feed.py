"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return matching jobs, newest first, without changing the source data."""
    city_key = normalize_city(city).casefold() if city and city.strip() else ""
    title_query = role_contains.strip().casefold() if role_contains else ""

    matches = (
        job for job in jobs
        if (not fresher_only or is_fresher(job))
        and (not city_key or normalize_city(job["city"]).casefold() == city_key)
        and title_query in job["title"].casefold()
    )
    # The input uses ISO dates. Sorting before deduplication keeps the newest copy.
    ordered = sorted(matches, key=lambda job: job.get("posted_on") or "", reverse=True)
    return [dict(job, city=normalize_city(job["city"])) for job in dedupe(ordered)]
