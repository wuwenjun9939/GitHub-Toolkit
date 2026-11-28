# RepoPilot

一个使用 Python 编写的跨平台命令行 GitHub 仓库管理工具，用于扫描和管理本地 GitHub 仓库，并提供克隆、更新、推送、项目构建等功能。

> 当前版本：`1.0`
>
> 项目仍在开发中。部分功能尚未经过完整的跨平台测试，使用前请先阅读下方的注意事项。

## 功能特性

- **本地仓库扫描**：扫描指定目录，识别 GitHub 仓库并显示仓库名称与本地路径。
- **仓库信息查询**：通过 GitHub API 查询仓库描述、默认分支和网页地址。
- **多种克隆方式**：
  - SSH：默认方式，需要提前配置 GitHub SSH 密钥。
  - HTTPS：通过 HTTPS 地址克隆。
  - ZIP：下载仓库默认分支的 ZIP 压缩包，可选择解压。
- **Git 操作**：
  - 更新本地仓库（`git pull`）。
  - 暂存更改、填写提交说明并推送。
  - 批量更新扫描到的仓库。
- **仓库管理**：查看 README、统计仓库大小、删除本地仓库。
- **项目构建辅助**：识别常见构建配置文件，生成构建命令，并在执行前检查所需工具。
- **构建工具安装辅助**：根据系统和安装配置，提示安装部分缺失的构建工具。
- **跨平台设计**：包含 Windows、Linux、macOS 的系统识别与部分工具安装配置。

## 支持的构建配置

当前可识别以下项目配置文件：

| 配置文件 | 构建类型 |
|---|---|
| `CMakeLists.txt` | CMake |
| `Makefile` / `makefile` | Make |
| `meson.build` | Meson |
| `Cargo.toml` | Rust Cargo |
| `go.mod` | Go |
| `pom.xml` | Maven |
| `build.gradle` / `build.gradle.kts` | Gradle |
| `pyproject.toml` | Python |

是否能够成功构建，取决于项目自身的构建脚本、依赖、编译器和系统环境。工具会在执行前显示构建方案并要求确认，不保证所有项目都能自动构建。

## 环境要求

- Python 3
- Git
- 可访问 GitHub 的网络连接
- 使用 SSH 克隆时，需要配置 GitHub SSH 密钥
- 使用构建功能时，需要对应项目所需的编译器和构建工具

Python 依赖：

- `requests`
- `psutil`

## 安装与运行

### 1. 获取项目

```bash
git clone https://github.com/<OWNER>/<REPOSITORY>.git
cd <REPOSITORY>
```

将 `<OWNER>` 和 `<REPOSITORY>` 替换为实际的 GitHub 用户名/组织名和仓库名。

也可以在 GitHub 仓库页面选择 **Code → Download ZIP** 下载源码。

### 2.（建议）创建虚拟环境

Windows：

```powershell
py -m venv .venv
.venv\Scripts\activate
```

Linux / macOS：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安装 Python 依赖

```bash
python -m pip install -r requirements.txt
```

### 4. 启动程序

```bash
python main.py
```

## 首次启动

首次启动时，程序会执行：

```bash
ssh -T git@github.com
```

用于测试 GitHub SSH 连接。若尚未配置 SSH 密钥，SSH 克隆可能无法使用；可以改用 HTTPS 克隆。

首次启动检测会创建用户主目录下的 `.github_manager_config` 标记文件。删除该文件后，下次启动会再次执行检测。

## 基本使用

启动后，程序会要求输入本地仓库存放目录：

- 输入已有目录：扫描该目录。
- 直接回车：使用当前工作目录。
- 输入不存在的目录：程序会提示路径无效。

扫描完成后，根据菜单输入操作。

### 主菜单

| 输入 | 功能 |
|---|---|
| 数字编号 | 选择列表中的本地仓库 |
| `owner/repo` | 查询或克隆指定 GitHub 仓库 |
| `r` | 刷新仓库列表 |
| `update` | 更新当前目录下扫描到的所有仓库 |
| `u` | 查看更新日志 |
| `s` | 退出程序 |
| 直接回车 | 重新选择仓库目录 |

### 本地仓库菜单

选择一个本地仓库后，可使用：

| 输入 | 功能 |
|---|---|
| `y` | 更新仓库（`git pull`） |
| `n` | 暂存更改、提交并推送 |
| `r` | 删除本地仓库目录 |
| `readme` | 查看仓库 README |
| `size` | 查看仓库目录大小 |
| `make` | 检测构建配置并尝试编译 |
| `q` | 取消当前操作 |

### 克隆方式

查询到远程仓库后，可以选择：

| 输入 | 方式 | 说明 |
|---|---|---|
| `s` 或直接回车 | SSH | 默认方式，需要 SSH 密钥 |
| `h` | HTTPS | 使用 HTTPS 克隆 |
| `d` | ZIP | 下载默认分支的 ZIP 文件，不包含 Git 提交历史 |

SSH 认证失败时，程序会询问是否改用 HTTPS 重试。

## 项目结构

```text
RepoPilot/
├── main.py             # 命令行入口与菜单交互
├── settings.py         # 版本号、API 地址、请求头和 Git 命令配置
├── system_tools.py     # 系统识别、工具检测与安装辅助
├── repository.py       # 本地仓库扫描、删除、README 和大小统计
├── github_api.py       # GitHub API 查询与 ZIP 下载
├── git_ops.py          # Git 克隆、更新、推送
├── builder.py          # 构建配置识别、构建计划与执行
├── utils.py            # 通用辅助函数
├── mingling.py         # 各平台工具安装命令配置
├── uplog.py            # 更新日志
├── config.py           # 首次启动检测
├── requirements.txt    # Python 依赖
├── README.md
└── LICENSE
```

## 注意事项

1. **推送操作会使用强制推送。** 当前 Git 推送命令配置为 `git push --force`，这可能覆盖远程分支历史。推送前请确认远程分支状态，并确保不会覆盖他人的提交。
2. **删除操作不可轻易撤销。** 删除仓库会移除本地目录及其中的文件。请确认路径和数据备份后再操作。
3. **SSH 与 HTTPS 的权限不同。** 私有仓库需要当前凭据具有访问权限。
4. **GitHub API 有请求限制。** 未登录的 API 请求可能触发速率限制。
5. **自动安装并非覆盖所有工具。** 可安装项目和命令取决于 `mingling.py` 中的配置、操作系统、发行版、包管理器及当前权限。
6. **构建命令会运行项目自身的构建脚本。** 请只对可信任的仓库使用自动构建功能，并在确认执行前检查显示的命令。
7. **请勿提交个人凭据。** 不要将 SSH 私钥、访问令牌、密码或个人敏感配置提交到公开仓库。

## 许可证

本项目采用 [MIT License](LICENSE)。

## 免责声明

本项目按现状提供，不提供任何明示或暗示的保证。使用者需要自行判断操作风险，并对克隆、推送、删除、软件安装及构建操作造成的影响负责。
