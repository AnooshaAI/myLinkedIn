"""Open LinkedIn job searches and rank saved listings locally."""

import argparse
import json
import re
import sys
import webbrowser
from pathlib import Path
from urllib.parse import urlencode

PROFILE = Path("profile.local.json")
LISTINGS = Path("jobs.local.json")
WORK_TYPES = {"remote": "2", "hybrid": "3", "on-site": "1"}


def initialize():
    for path, example in (
        (PROFILE, {"roles": [], "skills": [], "location": "", "work_type": ""}),
        (LISTINGS, [{"title": "", "company": "", "url": "", "description": ""}]),
    ):
        try:
            with path.open("x", encoding="utf-8") as file:
                json.dump(example, file, indent=2)
                file.write("\n")
            print(f"Created {path}")
        except FileExistsError:
            print(f"Keeping existing {path}")


def phrases(values, field):
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        raise ValueError(f"{field} must be a list of strings")
    return list(dict.fromkeys(value.strip().casefold() for value in values if value.strip()))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def search(profile, roles, days, open_browser):
    if not roles:
        raise ValueError("Add at least one target role to profile.local.json")
    location = profile.get("location", "")
    work_type = profile.get("work_type", "")
    if not isinstance(location, str) or not isinstance(work_type, str):
        raise ValueError("location and work_type must be strings")
    work_type = work_type.strip().casefold()
    if work_type and work_type not in WORK_TYPES:
        raise ValueError("work_type must be remote, hybrid, on-site, or empty")

    for role in roles:
        filters = {"keywords": role, "f_TPR": f"r{days * 86400}", "sortBy": "DD"}
        if location.strip():
            filters["location"] = location.strip()
        if work_type:
            filters["f_WT"] = WORK_TYPES[work_type]
        url = f"https://www.linkedin.com/jobs/search/?{urlencode(filters)}"
        print(url)
        if open_browser:
            webbrowser.open(url)


def contains_phrase(text, phrase):
    return re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text.casefold()) is not None


def rank(roles, skills):
    if not roles and not skills:
        raise ValueError("Add target roles or skills to profile.local.json")
    jobs = read_json(LISTINGS)
    if not isinstance(jobs, list):
        raise ValueError("jobs.local.json must contain a list of job listings")
    ranked = []
    for job in jobs:
        fields = ("title", "company", "url", "description")
        if not isinstance(job, dict) or not all(isinstance(job.get(key), str) for key in fields):
            raise ValueError("Each listing needs title, company, url, and description strings")
        if not job["title"].strip():
            continue
        matched_roles = [role for role in roles if contains_phrase(job["title"], role)]
        text = f"{job['title']}\n{job['description']}"
        matched_skills = [skill for skill in skills if contains_phrase(text, skill)]
        score = 3 * bool(matched_roles) + len(matched_skills)
        ranked.append((score, job, matched_roles, matched_skills))

    if not ranked:
        print("Add job listings to jobs.local.json to rank them.")
    for score, job, matched_roles, matched_skills in sorted(
        ranked, key=lambda entry: -entry[0]
    ):
        print(f"{score} points | {job['title']} | {job['company']}")
        print(f"  Roles: {', '.join(matched_roles) or 'none'}")
        print(f"  Skills: {', '.join(matched_skills) or 'none'}")
        if job["url"]:
            print(f"  {job['url']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="Create local profile and listings templates")
    search_command = commands.add_parser("search", help="Generate LinkedIn search links")
    search_command.add_argument("--days", type=int, choices=(1, 7, 30), default=7)
    search_command.add_argument("--open", action="store_true", help="Open links in your browser")
    commands.add_parser("rank", help="Rank listings saved in jobs.local.json")
    args = parser.parse_args()

    try:
        if args.command == "init":
            initialize()
            return 0
        profile = read_json(PROFILE)
        if not isinstance(profile, dict):
            raise ValueError("profile.local.json must contain a JSON object")
        roles = phrases(profile.get("roles", []), "roles")
        if args.command == "search":
            search(profile, roles, args.days, args.open)
        else:
            rank(roles, phrases(profile.get("skills", []), "skills"))
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
