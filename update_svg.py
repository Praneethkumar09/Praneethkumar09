import urllib.request
import json
import re
import os

USERNAME = "Praneethkumar09"

def get_github_stats():
    headers = {"User-Agent": "Mozilla/5.0"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # 1. Public Repos count
    req = urllib.request.Request(f"https://api.github.com/users/{USERNAME}", headers=headers)
    with urllib.request.urlopen(req) as resp:
        user_data = json.loads(resp.read().decode())
    repos_count = user_data.get("public_repos", 0)

    # 2. Total Stars count
    req_repos = urllib.request.Request(f"https://api.github.com/users/{USERNAME}/repos?per_page=100", headers=headers)
    with urllib.request.urlopen(req_repos) as resp:
        repos_data = json.loads(resp.read().decode())
    stars_count = sum(r.get("stargazers_count", 0) for r in repos_data)

    return repos_count, stars_count

def update_svg_file(filename, repos, stars):
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read()

    # Update Public Repos & Total Stars numbers inside the SVG
    content = re.sub(
        r'(Public Repos\s*:\s*<tspan[^>]*>)\d+(</tspan>)',
        rf'\g<1>{repos}\g<2>',
        content
    )
    content = re.sub(
        r'(Total Stars\s*:\s*<tspan[^>]*>)\d+(</tspan>)',
        rf'\g<1>{stars}\g<2>',
        content
    )

    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)

if __name__ == "__main__":
    repos, stars = get_github_stats()
    update_svg_file("readme-dark.svg", repos, stars)
    update_svg_file("readme-light.svg", repos, stars)
    print(f"Updated SVGs -> Repos: {repos}, Stars: {stars}")
