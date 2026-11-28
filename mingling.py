mlwin = {
    "settings": {
        "check": ["pip", "--version"],
        "install": ["python", "-m", "pip", "config", "set", "global.index-url", "https://pypi.tuna.tsinghua.edu.cn/simple"],
    },

    "Python": {
        "check": ["python", "-3.13", "--version"],
        "install": [
            "winget", "install",
            "--id", "Python.Python.3.13",
            "--exact"
        ],
    },

    "Git": {
        "check": ["git", "--version"],
        "install": [
            "winget", "install",
            "--id", "Git.Git",
            "--exact"
        ],
    },

    "CMake": {
        "check": ["cmake", "--version"],
        "install": [
            "winget", "install",
            "--id", "Kitware.CMake",
            "--exact"
        ],
    },

    "Ninja": {
        "check": ["ninja", "--version"],
        "install": [
            "winget", "install",
            "--id", "Ninja-build.Ninja",
            "--exact"
        ],
    },

    "Rust": {
        "check": ["rustc", "--version"],
        "install": [
            "winget", "install",
            "--id", "Rustlang.Rustup",
            "--exact"
        ],
    },

    "Go": {
        "check": ["go", "version"],
        "install": [
            "winget", "install",
            "--id", "GoLang.Go",
            "--exact"
        ],
    },

    "Node.js": {
        "check": ["node", "--version"],
        "install": [
            "winget", "install",
            "--id", "OpenJS.NodeJS.LTS",
            "--exact"
        ],
    },

    "requests": {
        "check": ["python", "-c", "import requests"],
        "install": ["pip", "install", "requests"],
    },
}
mllinux = {
    "Git": {
        "check": ["git", "--version"],
        "install": ["sudo", "apt", "install", "-y", "git"],
    },

    "CMake": {
        "check": ["cmake", "--version"],
        "install": ["sudo", "apt", "install", "-y", "cmake"],
    },

    "Ninja": {
        "check": ["ninja", "--version"],
        "install": ["sudo", "apt", "install", "-y", "ninja-build"],
    },

    "Go": {
        "check": ["go", "version"],
        "install": ["sudo", "apt", "install", "-y", "golang-go"],
    },
    "python": {
        "check": ["python3", "--version"],
        "install": ["sudo", "apt", "install", "-y", "python-is-python3", "python3-pip", "python3-requests"]
    }
}

mldarwin = {
    "Git": {
        "check": ["git", "--version"],
        "install": ["brew", "install", "git"],
    },
    "CMake": {
        "check": ["cmake", "--version"],
        "install": ["brew", "install", "cmake"],
    },
    "Ninja": {
        "check": ["ninja", "--version"],
        "install": ["brew", "install", "ninja"],
    },
    "Go": {
        "check": ["go", "version"],
        "install": ["brew", "install", "go"],
    },
    "python": {
        "check": ["python3", "--version"],
        "install": ["brew", "install", "python"],
    }
}