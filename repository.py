
"""本地仓库扫描、README、路径和删除操作。"""
import configparser
import os
import re
import stat
import subprocess
import time
from pathlib import Path
from shutil import rmtree

import psutil

from utils import allsize, format_size, size2, timel

def kill_git_by_path(folder):
    """结束与指定仓库路径有关的 Git 进程"""
    folder = os.path.normcase(os.path.abspath(folder))
    killed = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = (proc.info['name'] or "").lower()
            if name not in (
                "git.exe",
                "git-remote-https.exe",
                "git-remote-ssh.exe",
            ):
                continue
            cmdline = proc.info['cmdline'] or []
            command = os.path.normcase(" ".join(cmdline))
            if folder not in command:
                continue
            print(f"发现相关进程：{name} PID：{proc.pid}")
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except psutil.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)
            print(f"进程 {proc.pid} 已结束")
            killed = True
        except psutil.NoSuchProcess:
            continue
        except psutil.AccessDenied:
            print(f"进程 {proc.pid} 权限不足")
        except Exception as e:
            print(f"处理进程失败：{e}")
    return killed


def handle_remove_readonly(func, path, exc_info):
    """仅清除只读属性"""
    error = exc_info[1]
    if isinstance(error, PermissionError):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    else:
        raise error


def dirl(dirs):
    """获取用户指定的克隆目录。"""
    while True:
        if not dirs:
            print("目录不能为空，请重新输入。")
            continue
        if os.path.isdir(dirs):
            return os.path.abspath(dirs)
        confirm = input(
            f"目录不存在：{dirs}\n是否创建该目录？（y/n）："
        ).strip().lower()
        if confirm == "y":
            try:
                os.makedirs(dirs, exist_ok=True)
                return os.path.abspath(dirs)
            except OSError as e:
                print(f"创建目录失败：{e}")
        elif confirm == "n":
            print("请重新输入目录。")
            continue
        else:
            print("请输入 y 或 n。")
            continue


def remove(dir=None, file=None):
    """删除目录 / 文件"""
    if file is None and dir is None:
        print("没有指定要删除的文件或目录")
        return False
    if file is not None:
        if not os.path.isfile(file):
            print(f"文件 {file} 不存在或不是文件")
            return False
        try:
            os.remove(file)
            print(f"文件 {file} 删除成功")
            return True
        except PermissionError as e:
            print(f"文件 {file} 正在使用中：{e}")
            return False
        except OSError as e:
            print(f"文件删除失败：{e}")
            return False
    if dir is not None:
        if not os.path.isdir(dir):
            print(f"目录 {dir} 不存在或不是目录")
            return False
        try:
            rmtree(dir, onerror=handle_remove_readonly)
            print(f"文件夹 {dir} 删除成功")
            return True
        except PermissionError as e:
            print(f"删除失败：{dir}")
            print(f"异常类型：{type(e).__name__}")
            print(f"错误编号：{getattr(e, 'winerror', None)}")
            print(f"出错路径：{e.filename}")
            print(f"错误详情：{e}")
            print("正在结束相关进程，请稍候...")
            killexe = kill_git_by_path(dir)
            if killexe is True:
                print("相关进程已结束，尝试移动目录并删除...")
                try:
                    move_dir = Path(dir).with_name(
                        f"{Path(dir).name}_backup_{time.time_ns()}"
                    )
                    os.rename(dir, move_dir)
                    rmtree(move_dir, onerror=handle_remove_readonly)
                    print(f"文件夹 {dir} 已成功删除")
                    return True
                except OSError as e:
                    print(f"重试删除失败：{e}")
            return False
        except OSError as e:
            print(f"文件夹 {dir} 删除失败：{e}")
            return False


def split_repo_name(target):
    """验证并拆分 owner/repo，保留输入大小写。"""
    target = target.strip().strip("/")
    if target.count("/") != 1:
        return False
    owner, repo = target.split("/", 1)
    if (
        not re.fullmatch(r"[A-Za-z0-9-]+", owner)
        or not re.fullmatch(r"[A-Za-z0-9_.-]+", repo)
        or owner in {".", ".."}
        or repo in {".", ".."}
        or repo.endswith(".")
    ):
        return False
    return owner, repo


def parse_github_remote(remote_url):
    """识别 GitHub SSH、SSH URL 和 HTTPS 远程地址。"""
    remote_url = remote_url.strip()
    patterns = [
        r"^git@github\.com:([^/]+)/([^/]+?)(?:\.git)?/?$",
        r"^ssh://git@github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
        r"^https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
    ]
    for pattern in patterns:
        match = re.fullmatch(pattern, remote_url, re.IGNORECASE)
        if match:
            owner, repo = match.groups()
            return f"{owner}/{repo}"
    return False


def get_repo_info_by_git(folder):
    """使用 Git 命令获取 origin，兼容 worktree。"""
    try:
        result = subprocess.run(
            [
                "git", "-C", str(folder),
                "remote", "get-url", "origin",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
            timeout=10,
        )
        return parse_github_remote(result.stdout)
    except (OSError, subprocess.SubprocessError):
        return False


def get_repo_info(folder):
    """检查目录是否为 GitHub 仓库，并读取 origin。"""
    folder = Path(folder)
    git_path = folder / ".git"
    if not git_path.is_dir() and not git_path.is_file():
        return False
    # 优先使用 Git 命令，兼容 worktree。
    repo = get_repo_info_by_git(folder)
    if repo:
        return repo
    # Git 命令无法识别时，尝试读取普通仓库配置。
    if not git_path.is_dir():
        return False
    config_path = git_path / "config"
    if not config_path.is_file():
        return False
    config = configparser.ConfigParser(interpolation=None)
    try:
        config.read(config_path, encoding="utf-8")
        remote_url = config.get(
            'remote "origin"',
            "url",
            fallback="",
        )
    except (configparser.Error, OSError):
        return False
    if not remote_url:
        return False
    return parse_github_remote(remote_url)


def scan_repositories(root=None):
    """扫描指定目录下的一级子目录。"""
    start_time = time.perf_counter()
    root = Path(root or os.getcwd()).resolve()
    repositories = {}
    try:
        entries = root.iterdir()
        for entry in entries:
            if not entry.is_dir():
                continue
            repo = get_repo_info(entry)
            if not repo:
                continue
            if repo in repositories:
                print(f"发现重复仓库：{repo}")
                print(f"  已记录：{repositories[repo]}")
                print(f"  忽略目录：{entry}")
                continue
            repositories[repo] = str(entry)
        all_size = allsize(size2, repositories)
        haoshi = time.perf_counter() - start_time
        timel(haoshi)
        if not repositories:
            print("未发现任何 GitHub 仓库。")
        else:
            print(
                f"总共发现 {len(repositories)} 个仓库\n"
                f"总大小：{format_size(all_size)}\n"
            )
    except OSError as e:
        print(f"无法读取目录 {root}：{e}")
    return repositories


def readme(folder, show=True):
    """读取 GitHub 仓库 README，支持显示或返回内容。"""
    folder = Path(folder)
    if not folder.is_dir():
        print(f"错误：仓库目录不存在：{folder}")
        return False
    candidates = [
        "README.md",
        "README",
        "README.txt",
        "README.rst",
        "README.markdown",
    ]
    files = {
        file.name.lower(): file
        for file in folder.iterdir()
        if file.is_file()
    }
    readme_file = None
    for name in candidates:
        if name.lower() in files:
            readme_file = files[name.lower()]
            break
    if readme_file is None:
        if show:
            print("没有找到 README 文件。")
        return None
    try:
        content = readme_file.read_text(
            encoding="utf-8",
            errors="replace"
        )
        if show:
            print(f"\n{'=' * 50}")
            print(f"README 文件：{readme_file.name}")
            print(f"仓库目录：{folder.resolve()}")
            print("=" * 50)
            print(content)
            print(f"\n{'=' * 50}")
            print("README 读取完毕。")
        return content
    except OSError as e:
        print(f"读取 README 失败：{e}")
        return None
