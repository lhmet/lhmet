"""Render the language counts for original public repositories."""
import json
import os
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


def get(path):
    request = Request(
        f"https://api.github.com/{path}",
        headers={"Accept": "application/vnd.github+json",
                 "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                 "User-Agent": "LHMET profile language card"},
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def main():
    owner = quote(os.environ.get("GITHUB_REPOSITORY_OWNER", "lhmet"), safe="")
    counts = Counter()
    page = 1
    while True:
        repos = get(f"users/{owner}/repos?type=owner&per_page=100&page={page}")
        for repo in repos:
            if not repo["private"] and not repo["fork"]:
                language_path = quote(repo["name"], safe="")
                counts.update(get(f"repos/{owner}/{language_path}/languages").keys())
        if len(repos) < 100:
            break
        page += 1
    if not counts:
        raise ValueError("GitHub returned no languages. The previous card was preserved.")

    rows = sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))
    height = 65 + len(rows) * 26
    lines = "".join(
        f'<text x="20" y="{67 + i * 26}">{escape(language)}</text>'
        f'<text x="360" y="{67 + i * 26}" text-anchor="end" font-weight="700">{count}</text>'
        for i, (language, count) in enumerate(rows)
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="380" height="{height}" viewBox="0 0 380 {height}">'
        '<title>Languages in public repositories</title>'
        '<desc>Number of original public repositories using each language. A repository may count for several languages.</desc>'
        f'<rect x=".5" y=".5" width="379" height="{height - 1}" rx="8" fill="#fff" stroke="#d0d7de"/>'
        '<g font-family="system-ui,sans-serif" font-size="14" fill="#24292f">'
        '<text x="20" y="30" font-size="18" font-weight="700" fill="#0969da">Languages in public repositories</text>'
        '<text x="20" y="48" font-size="12">Number of repositories using each language</text>'
        f'{lines}</g></svg>\n'
    )
    Path(__file__).with_name("public-repository-languages.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
