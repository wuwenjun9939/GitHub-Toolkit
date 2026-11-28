import os
from pathlib import Path

CONFIG_FILE = Path.home() / ".github_manager_config"

def config():
    if CONFIG_FILE.exists():
        return

    print("首次启动，正在检测 GitHub SSH 连接...")
    os.system("ssh -T git@github.com")

    CONFIG_FILE.touch()
    print("首次启动配置完成！")