
"""通用格式化与仓库统计工具。"""
import os
from datetime import datetime

def timel(haoshi):
    """打印耗时信息"""
    if haoshi < 1:
        print(f"耗时：{haoshi * 1000:.2f} 毫秒")
    elif haoshi < 60:
        print(f"耗时：{haoshi:.2f} 秒")
    elif haoshi < 3600:
        minutes = int(haoshi // 60)
        seconds = haoshi % 60
        print(f"耗时：{minutes} 分 {seconds} 秒")
    else:
        hours = int(haoshi // 3600)
        minutes = int((haoshi % 3600) // 60)
        seconds = haoshi % 60
        print(f"耗时：{hours} 小时 {minutes} 分 {seconds} 秒")


def timeout(folder):
    """获取本地 Git 仓库的创建时间（近似克隆时间）。"""
    git_folder = os.path.join(folder, ".git")
    if not os.path.exists(git_folder):
        print("这不是一个 Git 仓库！")
        return None
    timestamp = os.path.getctime(git_folder)
    clone_time = datetime.fromtimestamp(timestamp)
    return clone_time.strftime("%Y-%m-%d %H:%M:%S")


def allsize(size, folder):
    """计算所有仓库的总大小。"""
    total_size = 0
    for name, path in folder.items():
        total_size += size(path)
    return total_size


def size2(folder):
    total_size = 0
    stack = [folder]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    try:
                        # 跳过 Windows Junction
                        if entry.is_junction():
                            continue
                        # 跳过符号链接
                        if entry.is_symlink():
                            continue
                        if entry.is_file(follow_symlinks=False):
                            total_size += entry.stat(
                                follow_symlinks=False
                            ).st_size
                        elif entry.is_dir(follow_symlinks=False):
                            stack.append(entry.path)
                    except OSError:
                        continue
        except OSError:
            continue
    return total_size


def format_size(total_size):
    """将字节大小转换为可读格式。"""
    units = ["B", "KB", "MB", "GB", "TB"]
    size_value = float(total_size)
    for unit in units:
        if size_value < 1024 or unit == "TB":
            break
        size_value /= 1024
    return f"{size_value:.2f} {unit}"
