VERSION_LOG = {
    "V1.0": {
        "add": [
            "成功研发1.0并开源此项目（并不保证会长期更新）"
        ]
    },
    "V0.9.6": {
        "Added": [
            "添加首次启动检查"
        ]
    },
    "V0.9.5": {
        "Fixed": [
            "修复删除目录（文件）的时候TypeError"
        ]
    },
    "V0.9.4": {
        "Added": [
            "新增删除文件"
        ]
    },
    "V0.9.3": {
        "Fixed": [
            "修改克隆仓库的时候按下 Ctrl+C 的处理"
        ]
    },
    "V0.9.2.1": {
        "Improved": [
            "优化时间代码"
        ]
    },
    "V0.9.2": {
        "Fixed": [
            "修改刷新仓库逻辑"
        ]
    },
    "V0.9.1": {
        "Improved": [
            "优化代码"
        ]
    },
    "V0.9.0": {
        "Added": [
            "新增 'uplog' 命令，用于查看更新日志。"
        ]
    },
    "V0.8.8.1": {
        "Fixed": [
            "修复 README 查看或选择其他选项后，返回时错误地回到目录选择界面的问题。"
        ]
    },
    "V0.8.6": {
        "Fixed": [
            "修复 Windows Junction 导致的仓库大小统计异常。"
        ],
        "Improved": [
            "优化仓库扫描性能。"
        ]
    }
}

def uplog():
    """更新日志代码"""
    print("\n" + "=" * 48)
    print("                 更新日志")
    print("=" * 48)
    for version, categories in VERSION_LOG.items():
        print(f"\n[{version}]")
        for category, changes in categories.items():
            print(f"\n  {category}:")
            for change in changes:
                print(f"    - {change}")
    print("\n" + "=" * 48)