# myLinkedIn

Generate LinkedIn job searches from your target roles, location, and work preferences. Save listings you want to compare and rank them against your skills locally.

## Quick start

Run these commands from the project directory with Python 3.9 or later. No packages are required.

```sh
python3 jobs.py init
```

Edit `profile.local.json` with your own preferences. Here is a sample profile.

```json
{
  "roles": ["Data Analyst", "Business Analyst"],
  "skills": ["SQL", "Python", "Tableau"],
  "location": "India",
  "work_type": "remote"
}
```

Use `remote`, `hybrid`, `on-site`, or an empty string for `work_type`. Leave `location` empty to omit that filter.

```sh
python3 jobs.py search
python3 jobs.py search --days 1 --open
```

Search prints one LinkedIn URL per target role. It defaults to postings from the last seven days. Use `--open` to open the links in your browser and review current results on LinkedIn.

Paste the listings you want to evaluate into the JSON array in `jobs.local.json`. Each listing has four string fields.

```json
[
  {
    "title": "Data Analyst",
    "company": "Example Company",
    "url": "",
    "description": "Build dashboards using SQL and Tableau."
  }
]
```

```sh
python3 jobs.py rank
```

A listing gets three points if its title matches any target role and one point for each distinct skill found in its title or description. The output shows the role and skills behind each score.

The profile and saved listings are Git-ignored. Searches send target role, location, and work type to LinkedIn when you open a link. The ranking command reads local files.
