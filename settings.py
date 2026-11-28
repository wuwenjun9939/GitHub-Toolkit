
"""项目常量与 Git 命令配置。"""

times = 3

mingling = {
    "clone": "git clone",
    "pull": "git pull",
    "push": "git push --force",
    "add": "git add .",
    "commit": "git commit -m",
}

GITHUB_API_URL = "https://api.github.com"
GITHUB_WEB_URL = "https://github.com"
HEADERS = {
    "User-Agent": "xiaowubot_github_manager",
    "Accept": "application/vnd.github+json",
}
TIMEOUT = (10, 60)
VER = "1.0"
