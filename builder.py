
"""项目构建类型识别、构建计划和编译执行。"""
import os
import platform
import re
import subprocess
import sys

from repository import readme
from system_tools import ensure_build_tools

def detect_build(folder):
    """检测项目中的构建配置文件。"""

    build_files = {
        "CMakeLists.txt": "CMake",
        "Makefile": "Make",
        "makefile": "Make",
        "meson.build": "Meson",
        "Cargo.toml": "Rust Cargo",
        "go.mod": "Go",
        "pom.xml": "Maven",
        "build.gradle": "Gradle",
        "build.gradle.kts": "Gradle",
        "pyproject.toml": "Python",
    }
    found = []
    seen = set()
    for filename, build_type in build_files.items():
        path = os.path.join(folder, filename)
        normalized_path = os.path.normcase(os.path.abspath(path))
        if os.path.isfile(path) and normalized_path not in seen:
            found.append((build_type, path))
            seen.add(normalized_path)
    return found


def show_build_instructions(content):
    """显示 README 中与构建相关的章节，并识别推荐的构建工具。"""
    lines = content.splitlines()
    sections = []
    recommended = None
    index = 0
    keywords = (
        r"build|compil|install|requirement|getting started|development|"
        r"构建|编译|安装|依赖|开发"
    )
    while index < len(lines):
        heading = re.match(
            r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$",
            lines[index],
        )
        if not heading or not re.search(
            keywords, heading.group(2), re.IGNORECASE
        ):
            index += 1
            continue
        level = len(heading.group(1))
        section = [lines[index]]
        index += 1
        while index < len(lines) and len(section) < 21:
            next_heading = re.match(
                r"^\s{0,3}(#{1,6})\s+",
                lines[index],
            )
            if next_heading and len(next_heading.group(1)) <= level:
                break
            section.append(lines[index])
            index += 1
        section_text = "\n".join(section)
        sections.extend(section)
        # 识别明确标注的推荐构建方式
        if recommended is None:
            match = re.search(
                r"\b(CMake|Make|Meson|Cargo|Maven|Gradle)\b"
                r"[^\n]{0,30}(推荐|recommended)",
                section_text,
                re.IGNORECASE,
            )
            if match:
                recommended = match.group(1).lower()
        if len(sections) >= 80:
            break
    if sections:
        print("README 中的构建相关说明（仅供参考，不会自动执行）：")
        print("\n".join(sections[:80]))
    else:
        print("README 中未找到明显的构建说明章节。")
    return recommended


def build_plan(folder, build_config):
    """根据构建配置返回命令列表和所需工具。"""
    build_type, config_path = build_config
    folder = os.path.abspath(folder)
    build_dir = os.path.join(folder, "build")
    if build_type == "CMake":
        return [
            ["cmake", "-S", folder, "-B", build_dir],
            ["cmake", "--build", build_dir],
        ], ["cmake"]
    if build_type == "Make":
        return [["make"]], ["make"]
    if build_type == "Meson":
        return [
            ["meson", "setup", build_dir, folder],
            ["meson", "compile", "-C", build_dir],
        ], ["meson", "ninja"]
    if build_type == "Rust Cargo":
        return [["cargo", "build", "--manifest-path", config_path]], [
            "cargo",
            "rustc",
        ]
    if build_type == "Go":
        return [["go", "build", "./..."]], ["go"]
    if build_type == "Maven":
        return [["mvn", "-f", config_path, "package"]], ["maven", "java"]
    if build_type == "Gradle":
        return [["gradle", "-p", folder, "build"]], ["gradle", "java"]
    if build_type == "Python":
        return [[
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--no-deps",
            "--no-build-isolation",
            "--wheel-dir",
            os.path.join(folder, "dist"),
            folder,
        ]], ["pip"]
    return None, []


def make(folder):
    """自动检测项目类型并尝试编译。"""
    folder = os.path.abspath(folder)
    if not os.path.isdir(folder):
        print("目录不存在！")
        return False
    content = readme(folder, show=False)
    if content:
        print("已读取 README，准备分析编译说明...")
    else:
        print("没有 README，尝试检测项目构建文件...")
    # 检测构建配置
    build_configs = detect_build(folder)
    if not build_configs:
        print("未识别到支持的构建配置文件。")
        return False
    system = platform.system()
    if system == "Windows":
        print("检测到 Windows 系统，建议使用 Visual Studio 或 MSVC 编译。")
    elif system == "Linux":
        print("检测到 Linux 系统，建议使用 GCC 或 Clang 编译。")
    elif system == "Darwin":
        print("检测到 macOS 系统，建议使用 Xcode 或 Clang 编译。")
    else:
        print(f"检测到未知系统：{system}，请确保已安装必要的编译工具。")
    print("检测到构建配置文件：")
    for build_type, path in build_configs:
        print(f"  - {build_type}: {path}")
    if len(build_configs) == 1:
        selected_config = build_configs[0]
    else:
        print("检测到多个构建配置：")
        for index, (build_type, path) in enumerate(build_configs, start=1):
            print(f"{index}. {build_type}: {path}")
        recommended = show_build_instructions(content)
        if recommended:
            print(f"README 推荐使用：{recommended}")
        else:
            print("README 未明确指定推荐的构建工具。")
        choice = input("请选择要使用的配置编号（q 取消）：").strip().lower()
        if choice == "q":
            print("已取消编译。")
            return False
        if not choice.isdecimal() or not 1 <= int(choice) <= len(build_configs):
            print("无效的配置编号，已取消编译。")
            return False
        selected_config = build_configs[int(choice) - 1]
    commands, required_tools = build_plan(folder, selected_config)
    if commands is None:
        print(f"暂不支持 {selected_config[0]} 项目的自动编译。")
        return False
    print(f"构建方案（{selected_config[0]}）：")
    for command in commands:
        print(f"  - {subprocess.list2cmdline(command)}")
    if not ensure_build_tools(required_tools):
        print("构建环境不满足要求，已停止编译。")
        return False
    confirm = input("确认执行以上构建命令？（y/n）：").strip().lower()
    if confirm not in ("y", "yes"):
        print("已取消编译。")
        return False
    for command in commands:
        print(f"\n执行构建命令：{subprocess.list2cmdline(command)}")
        try:
            result = subprocess.run(command, cwd=folder, check=False)
        except OSError as e:
            print(f"无法执行构建命令：{e}")
            return False
        if result.returncode != 0:
            print(f"构建失败，退出代码：{result.returncode}")
            return False
    print("构建成功！")
    return True
