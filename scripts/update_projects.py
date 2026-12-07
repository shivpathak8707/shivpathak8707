
import os
import re
import json
import urllib.request
from pathlib import Path
from html import escape

USERNAME = "shivpathak8707"
README = Path("README.md")

START = "<!-- PROJECTS:START -->"
END = "<!-- PROJECTS:END -->"

TOKEN = os.getenv("GITHUB_TOKEN", "")


def github_api(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Profile-Updater"
    }

    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    request = urllib.request.Request(
        url,
        headers=headers
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def safe_text(text):
    text = " ".join(str(text).split())
    text = escape(text, quote=False)

    return re.sub(
        r"([\\`*_{}\[\]#|!~])",
        r"\\\1",
        text
    )


def clean_name(name):
    name = name.replace("_", " ").replace("-", " ")
    return safe_text(name)


def get_repositories():
    repositories = []
    page = 1

    while True:
        url = (
            f"https://api.github.com/users/{USERNAME}/repos"
            f"?type=owner&sort=pushed&direction=desc"
            f"&per_page=100&page={page}"
        )

        batch = github_api(url)
        repositories.extend(batch)

        if len(batch) < 100:
            break

        page += 1

    return repositories


def should_include(repo):
    name = repo["name"].lower()

    if name == USERNAME.lower():
        return False

    if repo.get("private"):
        return False

    if repo.get("fork"):
        return False

    if repo.get("archived"):
        return False

    if repo.get("disabled"):
        return False

    excluded_words = [
        "leetcode",
        "hackerrank",
        "codeforces",
        "codechef",
        "geeksforgeeks",
        "potd"
    ]

    if any(word in name for word in excluded_words):
        return False

    if name in ["dsa", "dsa-practice", "dsa-solutions"]:
        return False

    if "hide-from-profile" in repo.get("topics", []):
        return False

    return True


def get_project_icon(repo):
    name = repo["name"].lower()
    language = repo.get("language") or ""

    if language == "Swift" or "clubify" in name:
        return "📱"

    if "ai" in name.split("-") or "copilot" in name:
        return "🤖"

    if language in ["JavaScript", "TypeScript", "HTML", "CSS"]:
        return "🌐"

    if language == "Python":
        return "🐍"

    if language == "Java":
        return "☕"

    if language in ["C++", "C"]:
        return "💻"

    return "🚀"


def generate_projects():
    repositories = get_repositories()
    sections = []

    for repo in repositories:

        if not should_include(repo):
            continue

        name = clean_name(repo["name"])
        url = repo["html_url"]
        icon = get_project_icon(repo)

        description = safe_text(
            repo.get("description")
            or "A software development project. Explore the repository for more details."
        )

        languages = github_api(repo["languages_url"])

        technologies = [
            safe_text(language)
            for language in languages.keys()
        ]

        if not technologies:
            technologies = [
                safe_text(repo.get("language") or "Not specified")
            ]

        tech_text = " • ".join(technologies)

        section = (
            f"### {icon} [{name}]({url})\n\n"
            f"{description}\n\n"
            f"**Technologies:** {tech_text}"
        )

        sections.append(section)

    if not sections:
        return "No public projects available yet."

    return "\n\n".join(sections)


def update_readme():
    content = README.read_text(encoding="utf-8")

    if content.count(START) != 1 or content.count(END) != 1:
        raise RuntimeError(
            "Project markers missing or duplicated in README.md"
        )

    before, remaining = content.split(START, 1)
    _, after = remaining.split(END, 1)

    projects = generate_projects()

    updated = (
        before
        + START
        + "\n\n"
        + projects
        + "\n\n"
        + END
        + after
    )

    README.write_text(updated, encoding="utf-8")

    print("Featured Projects updated successfully.")


if __name__ == "__main__":
    update_readme()
