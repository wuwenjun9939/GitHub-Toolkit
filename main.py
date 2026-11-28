import os
import sys
from getpass import getuser
from pathlib import Path
from time import sleep

from builder import make
from config import config
from github_api import (
    download_zip,
    get_github_repo_info,
    check_internet_connection,
    remote,
)
from git_ops import clone_repo, run_git_action, update
from repository import (
    format_size,
    readme,
    remove,
    scan_repositories,
    size2,
    split_repo_name,
)
from settings import GITHUB_WEB_URL, VER, times
from system_tools import check_system
from uplog import uplog

def main(l=None):
    config()
    while True:
        if not l:
            pass
        root = input(f"请输入仓库目录（默认 {os.getcwd()}）：")
        os_name, system = check_system()
        if not root:
            root = Path.cwd()
        else:
            root = Path(root).expanduser()
        if os.path.isdir(root):
            root = root.resolve()
        if os.path.isfile(root):
            print(f"{root} 是文件啊，你输错了吧？")
            sleep(times)
            continue
        if not os.path.isdir(root) and not os.path.isfile(root):
            print(f"路径 {root} 写错了吧？")
            sleep(times)
            continue
        if os.name == "nt":
            os.system("cls")
            os.system("title GitHub 仓库管理工具")
        else:
            os.system("clear")
        while 1:
            os.system("cls" if os.name == "nt" else "clear")
            if l == "r":
                print("仓库列表已刷新")
            print("=" * 48)
            print(f"          GitHub 仓库管理工具 V{VER}")
            print("=" * 48)
            print("作者：小吴")
            print(f"当前系统：{os_name} 基于 {system}")
            print(f"当前选择目录：{root}")
            print("\n正在扫描本地仓库...\n")
            repositories = scan_repositories(root)
            if repositories:
                print("\n本地仓库列表：")
                for index, (name, folder) in enumerate(
                    repositories.items(),
                    start=1,
                ):
                    print(f"{index}. {name} -> {folder}")
                print("\n菜单：\nr. 刷新仓库\ns. 关闭\n回车重新选择目录\nupdate. 更新所有仓库\n1 或 username/repo 是打开某一个仓库")
            else:
                print(f"您可以输入 owner/repo 来克隆新的仓库，当前目录 {root} 下没有任何可用的 GitHub 仓库。")
                print("\n菜单：\nr. 刷新仓库\ns. 关闭\n回车重新选择目录")
            l = None
            target = input(
                "\n请输入："
            ).strip()
            folder = None
            parsed = None
            if not target:
                os.system("cls" if os.name == "nt" else "clear")
                break
            if target.lower() == "r":
                l = "r"
                continue
            elif target.lower() == "s":
                os.system("cls" if os.name == "nt" else "clear")
                print("已退出 GitHub 仓库管理工具")
                sys.exit(0)
            elif target.lower() == "update":
                if repositories == {} and list(repositories.values()) == []:
                    print("当前目录没有任何仓库，无法更新")
                    sleep(times)
                    continue
                for folder in repositories.values():
                    print("准备更新：", repr(folder))
                    update(folder)
                continue
            elif target.lower() == "u":
                os.system("cls" if os.name == "nt" else "clear")
                uplog()
                sleep(10)
                continue
            elif target in ("owner/repo", "username/repo"):
                print("不是，你还真输啊？这个是提示你输入仓库的 owner/repo 格式的，别直接输这个")
                sleep(times)
                continue
            if target.lstrip("-").isdecimal():
                # 输入编号：按列表顺序选择本地仓库
                index = int(target)
                repo_list = list(repositories.items())
                if len(repo_list) == 0:
                    print(f"当前目录 {root} 没有任何仓库")
                    continue
                elif len(repo_list) == 1:
                    print(f"目录 {root} 只有一个仓库，那就只操作他咯")
                    index = 1
                if not 1 <= index <= len(repo_list):
                    if index > len(repo_list):
                        print(f"你输入的编号 {index} 大于仓库数量 {len(repo_list)}，请重新输入")
                    else:
                        print(f"你输入的编号 {index} 小于 1，请重新输入")
                    sleep(times)
                    continue
                target, folder = repo_list[index - 1]
                print(f"\n已选择仓库：{target}")
                description = "无"
                repo1 = remote(target)
                if isinstance(repo1, dict):
                    description = repo1.get("description") or "无"
                elif repo1 is None:
                    description = "无"
                else:
                    print("无法获取仓库信息，请检查网络或 GitHub API 限流情况。")
                    sleep(times)
                    pass
                print(f"描述：{description}")
                print(f"本地路径：{folder}")
                # 编号对应的仓库名称也需要拆分
                parsed = split_repo_name(target)
            else:
                # 输入名称：按大小写精确匹配
                parsed = split_repo_name(target)
                if not parsed:
                    print("格式错误，请输入仓库编号或 owner/repo。")
                    sleep(times)
                    continue
                owner, repo = parsed
                target = f"{owner}/{repo}"
                folder = repositories.get(target)
            if not parsed:
                print("无法解析仓库名称。")
                sleep(times)
                continue
            owner, repo = parsed
            target = f"{owner}/{repo}"
            # 按 owner/repo 完整匹配，区分大小写。
            folder = repositories.get(target)
            if folder:
                print(f"\n找到本地仓库：{folder}")
                print("y：更新\nn：推送\nr：删除\nreadme：查看readme内容\nsize：查看文件夹大小\nmake：编译项目\nq：取消")
                choice = input(
                    "请输入："
                ).strip().lower()
                if choice == "q":
                    continue
                elif choice == "r":
                    rm = remove(folder)
                    if rm is True:
                        print(f"文件夹 {folder} 删除成功")
                    else:
                        print(f"文件夹 {folder} 删除失败")
                    continue
                elif choice == "readme":
                    input(readme(folder))
                    continue
                elif choice == "size":
                    print(f"仓库 {target} 大小为：{format_size(size2(folder))}")
                    sleep(times)
                    continue
                elif choice == "make":
                    make(folder)
                    sleep(times)
                    continue
                run_git_action(folder, choice)
                continue
            print(f"\n本地未找到仓库：{target}")
            print("正在查询 GitHub API...")
            repo_info = get_github_repo_info(owner, repo)
            if repo_info is None:
                if not check_internet_connection():
                    print("互联网连接不可用，请检查网络或代理设置。")
                    print(f"即将在{times}秒后退出")
                    sleep(times)
                    sys.exit(0)
                continue
            # 使用 GitHub API 返回的实际名称，避免仓库大小写差异。
            if repo_info is False:
                continue
            actual_owner = repo_info.get("owner", {}).get("login", owner)
            actual_repo = repo_info.get("name", repo)
            print(f"\n仓库：{actual_owner}/{actual_repo}")
            print(f"描述：{repo_info.get('description') or '无描述'}")
            print(f"默认分支：{repo_info.get('default_branch') or '未知'}")
            print(f"网页：{repo_info.get('html_url', GITHUB_WEB_URL)}")
            confirm = input(
                f"\n请输入要克隆的仓库目录（默认：{root}）："
            ).strip()
            if not confirm:
                confirm = root
            from repository import dirl
            dest_folder = dirl(confirm)
            print("s：ssh 克隆\nh：https 克隆\nd：download 下载zip包\n默认使用 ssh 克隆")
            method_choice = input(
                "请选择："
            ).strip().lower()
            if method_choice in ("ssh", "s", ""):
                method = "ssh"
            elif method_choice in ("https", "h"):
                method = "https"
            elif method_choice in ("download", "d"):
                download_zip(actual_owner, actual_repo, dest_folder)
                continue
            else:
                print(f"{method_choice} 为无效选项")
                sleep(times)
                continue
            try:
                clone_repo(
                    actual_owner,
                    actual_repo,
                    dest_folder,
                    method=method,
                )
            except KeyboardInterrupt:
                continue


if __name__ == "__main__":
    try:
        main()
    except TimeoutError as e:
        print(f"连接超时，原因：{e}")
    except TypeError as e:
        print(e)
    except KeyboardInterrupt:
        os.system("cls" if os.name == "nt" else "clear")
        print(f"用户 {getuser()} 已按下 Ctrl+C，程序终止。")
    except MemoryError:
        print("内存爆炸啦~")
    except RecursionError as e:
        print(e)
    except ValueError as e:
        print(f"发生值错误：{e}")
    except Exception as e:
        print(f"发生未处理的异常：{e}")
        import traceback
        traceback.print_exc()
