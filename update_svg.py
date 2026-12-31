import json
import os
import re
import urllib.request

USERNAME = "Praneethkumar09"

def get_github_stats():
    headers = {"User-Agent": "Mozilla/5.0"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(f"https://api.github.com/users/{USERNAME}", headers=headers)
    with urllib.request.urlopen(req) as resp:
        user_data = json.loads(resp.read().decode())
    repos_count = user_data.get("public_repos", 0)

    req_repos = urllib.request.Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100", headers=headers
    )
    with urllib.request.urlopen(req_repos) as resp:
        repos_data = json.loads(resp.read().decode())
    stars_count = sum(r.get("stargazers_count", 0) for r in repos_data)

    contributions = get_contributions_graphql(USERNAME, token)
    return repos_count, stars_count, contributions

def get_contributions_graphql(username, token):
    if not token:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
    return (
        data.get("data", {})
        .get("user", {})
        .get("contributionsCollection", {})
        .get("contributionCalendar", {})
        .get("totalContributions")
    )

def update_svg_file(filename, repos, stars, contributions):
    if not os.path.exists(filename):
        return
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read()

    content = re.sub(
        r'(Public Repos:\s*</text>\s*<text[^>]*>)\d+(</text>)',
        rf'\g<1>{repos}\g<2>',
        content,
    )
    content = re.sub(
        r'(Total Stars:\s*</text>\s*<text[^>]*>)\d+(</text>)',
        rf'\g<1>{stars}\g<2>',
        content,
    )
    if contributions is not None:
        content = re.sub(
            r'(Contributions:\s*</text>\s*<text[^>]*>)\d+\+?(</text>)',
            rf'\g<1>{contributions}\g<2>',
            content,
        )

    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)

if __name__ == "__main__":
    repos, stars, contributions = get_github_stats()
    update_svg_file("readme-dark.svg", repos, stars, contributions)
    print(f"Updated -> Repos: {repos}, Stars: {stars}, Contributions: {contributions}")
