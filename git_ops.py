
"""Git 克隆、更新、推送等操作。"""
import shlex
import subprocess
from pathlib import Path

from repository import remove
from settings import mingling

def update(folder):
    """更新本地 Git 仓库。"""
    folder = Path(folder)
    print(f"检查仓库：{folder}")
    print(f"目录是否存在：{folder.exists()}")
    print(f"是否为目录：{folder.is_dir()}")
    print(f"是否为 Git 仓库：{(folder / '.git').exists()}")
    if not folder.is_dir():
        print(f"目录不存在：{folder}")
        return
    result = subprocess.run(
        ["git", "-C", str(folder), "pull"],
        check=False
    )
    if result.returncode != 0:
        print(f"更新失败：{folder}")


def run_command(command):
    """执行 Git 命令并返回成功与否。"""
    print(f"\n执行命令：{subprocess.list2cmdline(command)}")
    try:
        result = subprocess.run(command, check=False)
    except OSError as e:
        print(f"无法执行命令：{e}")
        print("请检查 Git 是否已安装并加入 PATH。")
        return False
    if result.returncode == 0:
        print("操作成功！")
        return True
    print(f"操作失败，退出代码：{result.returncode}")
    return False


def clone_repo(owner, repo, dest_folder, method="ssh"):
    """使用 git clone 克隆完整仓库，不使用 ZIP。"""
    dest_folder = Path(dest_folder).resolve()
    target = dest_folder / repo
    if target.exists():
        print(f"目标路径已存在，正在删除：{target}")
        if not remove(target):
            print(f"无法删除目标路径：{target}")
            return False
    try:
        dest_folder.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(f"无法创建目标目录：{e}")
        return False
    if method == "ssh":
        url = f"git@github.com:{owner}/{repo}.git"
    elif method == "https":
        url = f"https://github.com/{owner}/{repo}.git"
    else:
        print("不支持的克隆方式。")
        return False
    # 使用原先定义的 mingling 构造命令。
    command = shlex.split(mingling["clone"])
    command.extend([url, str(target)])
    print(f"\n准备克隆仓库：{owner}/{repo}")
    print(f"克隆方式：{method.upper()}")
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as e:
        print(f"无法执行 Git：{e}")
        return False
    if result.returncode == 0:
        if result.stdout:
            print(result.stdout, end="")
        print(f"克隆成功：{target}")
        print("已获得完整 Git 仓库，可以继续 pull 和 push。")
        return True
    error_text = result.stderr or result.stdout or ""
    print(error_text or f"克隆失败，退出代码：{result.returncode}")
    # 仅当 SSH 认证或权限错误时，询问是否回退 HTTPS。
    ssh_auth_error = (
        method == "ssh"
        and any(
            message in error_text.lower()
            for message in (
                "permission denied (publickey)",
                "could not read from remote repository",
                "publickey",
            )
        )
    )
    if ssh_auth_error:
        retry = input(
            "\nSSH 认证失败，是否改用 HTTPS 重试？（y/n）："
        ).strip().lower()
        if retry == "y":
            # 失败的 git clone 可能留下目标目录。
            # 只有确认目录是本次克隆产生的残留时才清理。
            if target.exists():
                print(
                    "克隆失败后目标目录仍存在。"
                    "为避免误删数据，请手动检查："
                )
                print(target)
                return False
            return clone_repo(
                owner,
                repo,
                dest_folder,
                method="https",
            )
    return False


def run_git_action(folder, choice):
    """执行本地仓库更新或提交并推送。"""
    if choice == "y":
        print(f"\n准备更新：{folder}")

        command = ["git", "-C", str(folder)]
        command.extend(shlex.split(mingling["pull"])[1:])
        return run_command(command)
    elif choice == "n":
        print(f"\n准备提交并推送：{folder}")
        # 第一步：暂存所有更新
        command = ["git", "-C", str(folder)]
        command.extend(shlex.split(mingling["add"])[1:])
        if not run_command(command):
            return False
        # 检查是否有已暂存的更改
        result = subprocess.run(
            ["git", "-C", str(folder), "diff", "--cached", "--quiet"],
            capture_output=True,
        )
        if result.returncode == 0:
            print("没有需要提交的更改，跳过 commit 和 push。")
            return True
        if result.returncode != 1:
            print("检查暂存区失败，停止操作。")
            return False
        # 第二步：填写提交说明
        message = input("请输入本次更新的说明：").strip()
        if not message:
            print("提交说明不能为空，已取消提交。")
            return False
        command = ["git", "-C", str(folder)]
        command.extend(shlex.split(mingling["commit"])[1:])
        command.append(message)
        if not run_command(command):
            return False
        # 第三步：推送到远程仓库
        command = ["git", "-C", str(folder)]
        command.extend(shlex.split(mingling["push"])[1:])
        return run_command(command)
    elif choice == "q":
        print("已取消操作。")
        return False
    else:
        print("无效选项，请输入 y、n 或 q。")
        return False
