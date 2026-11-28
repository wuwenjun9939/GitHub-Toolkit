
"""GitHub API 查询与 ZIP 下载。"""
import shutil
import zipfile
from pathlib import Path

import requests

from repository import remove
from settings import GITHUB_API_URL, GITHUB_WEB_URL, HEADERS, TIMEOUT

def download_zip(owner, repo, dest_folder):
    """下载 GitHub 仓库 ZIP 文件并解压到独立目录。"""
    dest_folder = Path(dest_folder).resolve()
    dest_folder.mkdir(parents=True, exist_ok=True)
    zip_path = dest_folder / f"{repo}.zip"
    extract_folder = dest_folder / f"{repo}-source"
    try:
        # 获取仓库默认分支
        api_url = f"{GITHUB_API_URL}/repos/{owner}/{repo}"
        response = requests.get(
            api_url,
            headers=HEADERS,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        default_branch = response.json().get("default_branch")
        if not default_branch:
            print("无法获取仓库默认分支。")
            return False
        # 构建 ZIP 下载地址
        zip_url = (
            f"{GITHUB_WEB_URL}/{owner}/{repo}"
            f"/archive/refs/heads/{default_branch}.zip"
        )
        print(f"仓库默认分支：{default_branch}")
        print(f"正在下载：{zip_url}")
        # 下载 ZIP
        response = requests.get(
            zip_url,
            headers=HEADERS,
            stream=True,
            timeout=TIMEOUT
        )
        response.raise_for_status()
        with open(zip_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"下载完成：{zip_path}")
        # 验证 ZIP 文件
        if not zipfile.is_zipfile(zip_path):
            print("下载文件不是有效的 ZIP 压缩包。")
            return False
        extra = input(
            f"是否解压到 {extract_folder}？（y/N）："
        ).strip().lower()
        if extra not in ("y", "yes"):
            print("跳过解压，保留 ZIP 文件。")
            return True
        if extract_folder.exists():
            print(f"目标目录已存在：{extract_folder}")
            return False
        extract_folder.mkdir(parents=True)
        shutil.unpack_archive(
            str(zip_path),
            str(extract_folder)
        )
        print(f"已解压到：{extract_folder}")
        remove(zip_path)
        print("已删除 ZIP 临时文件。")
        return True
    except requests.RequestException as e:
        print(f"下载失败：{e}")
    except (OSError, shutil.ReadError, zipfile.BadZipFile) as e:
        print(f"文件处理失败：{e}")
    if zip_path.exists():
        try:
            zip_path.unlink()
        except OSError:
            pass
    return False


def remote(url):
    """获取 GitHub 仓库信息，成功返回 JSON，失败返回 False。"""
    url1 = f"{GITHUB_API_URL}/repos/{url}"
    try:
        r = requests.get(
            url1,
            headers=HEADERS,
            timeout=TIMEOUT
        )
        if r.status_code == 200:
            return r.json()
        elif r.status_code == 403:
            print("速率被限制")
        elif r.status_code == 404:
            print(f"仓库 {url} 不存在或被删除")
    except requests.RequestException as e:
        print("请求时发生网络错误")
    
    return False


def get_github_repo_info(owner, repo):
    """获取 GitHub 仓库信息，成功返回 JSON，失败返回 False。"""
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}"
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        if response.status_code == 200:
            return response.json()
        if response.status_code == 404:
            print(f"仓库 {owner}/{repo} 不存在，或当前账号无权访问。")
            return False
        elif response.status_code == 403:
            print("GitHub API 请求受限，可能触发了速率限制。")
            remaining = response.headers.get("X-RateLimit-Remaining")
            reset = response.headers.get("X-RateLimit-Reset")
            if remaining is not None:
                print(f"剩余请求次数：{remaining}")
            if reset:
                from datetime import datetime, timezone
                reset_time = datetime.fromtimestamp(
                    int(reset), tz=timezone.utc
                )
                print(f"限流重置时间（UTC）：{reset_time:%Y-%m-%d %H:%M:%S}")
            print(response.text[:300])
        else:
            print(f"GitHub API 返回状态码：{response.status_code}")
            print(response.text[:300])
    except requests.RequestException as e:
        print(f"访问 GitHub 失败：{e}")
    return False


def check_internet_connection():
    """检查互联网连接是否可用。"""
    try:
        response = requests.get(
            "https://www.baidu.com/",
            timeout=5,
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


def online_check(owner=None, repo=None):
    """检查指定 GitHub 仓库是否可访问。"""
    if not owner or not repo:
        print("请提供 owner 和 repo。")
        return False
    return get_github_repo_info(owner, repo) is not False
