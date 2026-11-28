
"""操作系统识别、构建工具检测与安装。"""
import os
import platform
import shutil
import subprocess
import sys

import mingling as ml1

def get_commands(package):
    """根据操作系统返回安装命令。"""
    system = platform.system()
    distro_id = "未知系统"
    if system == "Windows":
        config = ml1.mlwin
    elif system == "Darwin":
        config = ml1.mldarwin
    elif system == "Linux":
        # 识别 Linux 发行版
        distro = {}
        try:
            with open("/etc/os-release", encoding="utf-8") as f:
                for line in f:
                    if "=" in line:
                        key, value = line.strip().split("=", 1)
                        distro[key] = value.strip('"')
        except OSError:
            pass
        distro_id = distro.get("ID", "").lower()
        if distro_id in ("ubuntu", "debian"):
            config = ml1.mllinux
        elif distro_id in ("arch", "manjaro"):
            config = ml1.mlarch
        elif distro_id in ("fedora",):
            config = ml1.mlfedora
        elif distro_id in ("opensuse-tumbleweed", "opensuse-leap"):
            config = ml1.mlopensuse
        elif distro_id == "alpine":
            config = ml1.mlalpine
        elif distro_id == "void":
            config = ml1.mlvoid
        else:
            raise OSError(f"暂不支持的 Linux 发行版：{distro_id or '未知'}")
    else:
        raise OSError(f"不支持的操作系统：{system}")
    return config[package]["install"], distro_id


def check_system():
    """检查当前操作系统类型。"""
    system = platform.system()
    os_name = "未知系统"
    if system == "Windows":
        os_name = "Windows"
    elif system == "Linux":
        if "WSL_DISTRO_NAME" in os.environ:
            os_name = "WSL"
        else:
            os_name = "Linux"
    elif system == "Android" or sys.platform == "android":
        os_name = "Android"
    elif system == "Darwin":
        os_name = "macOS"
    return os_name, system


def ensure_build_tools(required_tools):
    """检查构建工具，缺少时询问是否安装。"""
    _, system = check_system()
    if system == "Windows":
        install_config = ml1.mlwin
    elif system == "Linux":
        install_config = ml1.mllinux
    elif system == "Darwin":
        install_config = ml1.mldarwin
    else:
        print(f"暂不支持自动安装工具：{system}")
        return False
    # 首先检查所有构建工具
    tool_results = check_tools(required_tools)
    missing = [
        name for name, installed in tool_results.items()
        if not installed
    ]
    if not missing:
        print("所有构建工具均已安装。")
        return True
    print("缺少以下构建工具：")
    for name in missing:
        print(f"  - {name}")
    # 安装配置的键名可能是 CMake、Node.js 等，构建计划则通常使用小写名称。
    config_by_name = {key.casefold(): value for key, value in install_config.items()}
    aliases = {
        "cargo": "rust", "rustc": "rust", "node": "node.js",
        "python3": "python", "golang": "go",
    }

    # 逐个询问是否安装
    for name in missing:
        config_key = aliases.get(name.casefold(), name.casefold())
        config = config_by_name.get(config_key)
        if config is None:
            print(f"[!] 暂无 {name} 的自动安装配置，跳过。")
            return False
        confirm = input(
            f"是否安装 {name}？（y/n）："
        ).strip().lower()
        if confirm not in ("y", "yes"):
            print(f"已取消安装：{name}")
            return False
        print(f"正在安装 {name}...")
        try:
            result = subprocess.run(
                config["install"],
                check=False
            )
        except OSError as e:
            print(f"安装命令执行失败：{e}")
            return False
        if result.returncode != 0:
            print(f"[×] {name} 安装失败。")
            return False
        print(f"[√] {name} 安装命令执行完成。")
    # 安装完成后重新检查
    print("\n正在重新检查构建工具...")
    tool_results = check_tools(required_tools)
    failed = [
        name for name, installed in tool_results.items()
        if not installed
    ]
    if failed:
        print("以下工具仍然无法检测到：")
        for name in failed:
            print(f"  - {name}")
        print("可能需要重新打开终端以刷新 PATH。")
        return False
    print("所有构建工具检查通过。")
    return True


def check_component(name, config):
    result = subprocess.run(
        config["check"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False
    )
    if result.returncode == 0:
        print(f"[√] {name} 已安装")
        return True
    print(f"[×] {name} 未安装")
    return False


def install_component(name, config):
    if check_component(name, config):
        return True
    confirm = input(f"是否安装 {name}？（y/n）：").strip().lower()
    if confirm != "y":
        print(f"跳过：{name}")
        return False
    result = subprocess.run(config["install"], check=False)
    if result.returncode == 0:
        print(f"[√] {name} 安装命令执行完成")
        return True
    print(f"[×] {name} 安装失败")
    return False


def check_tools(required=None):
    """检查系统中安装的开发工具。"""
    tools = {
        # 基础工具
        "git": ["git", "--version"],
        "python": [sys.executable, "--version"],
        "pip": [sys.executable, "-m", "pip", "--version"],

        # C / C++
        "gcc": ["gcc", "--version"],
        "g++": ["g++", "--version"],
        "clang": ["clang", "--version"],
        "clang++": ["clang++", "--version"],
        "cmake": ["cmake", "--version"],
        "make": ["make", "--version"],
        "ninja": ["ninja", "--version"],
        "meson": ["meson", "--version"],
        "msbuild": ["msbuild", "-version"],
        "nmake": ["nmake", "/?"],
        "nasm": ["nasm", "-v"],

        # Rust
        "cargo": ["cargo", "--version"],
        "rustc": ["rustc", "--version"],

        # Go
        "go": ["go", "version"],

        # Java
        "java": ["java", "-version"],
        "javac": ["javac", "-version"],
        "maven": ["mvn", "-version"],
        "gradle": ["gradle", "--version"],

        # JavaScript / TypeScript
        "node": ["node", "--version"],
        "npm": ["npm", "--version"],
        "pnpm": ["pnpm", "--version"],
        "yarn": ["yarn", "--version"],

        # .NET
        "dotnet": ["dotnet", "--version"],

        # 其他语言
        "ruby": ["ruby", "--version"],
        "php": ["php", "--version"],
        "swift": ["swift", "--version"],
        "perl": ["perl", "--version"],
    }
    results = {}
    # 如果没有指定工具，就检查全部
    selected = required if required is not None else tools.keys()
    for tool in selected:
        if tool not in tools:
            print(f"未知工具：{tool}")
            results[tool] = False
            continue
        command = tools[tool]
        if not shutil.which(command[0]):
            print(f"[×] {tool}：未安装")
            results[tool] = False
            continue
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                output = (result.stdout + result.stderr).strip()
                print(f"[√] {tool}：{output.splitlines()[0]}")
                results[tool] = True
            else:
                print(f"[!] {tool}：执行失败")
                results[tool] = False
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"[!] {tool}：检测失败：{e}")
            results[tool] = False
    return results
