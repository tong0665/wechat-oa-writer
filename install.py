"""Install the article-writing skill from a local checkout without overwriting it."""

import os
from pathlib import Path
import shutil
import sys

SKILL_NAME = "gongzhonghao-paiban"
FILES = ("SKILL.md", "agents/openai.yaml", "references/delivery.md", "scripts/wechat_draft.py")


def main():
    if sys.version_info < (3, 9) or os.name != "posix":
        sys.exit("请在 macOS、Linux 或 WSL 中使用 Python 3.9 或更高版本。")

    source = Path(__file__).resolve().parent
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    target = home / "skills" / SKILL_NAME
    for name in FILES:
        path = source / name
        if not path.is_file() or path.is_symlink() or path.resolve() != path:
            sys.exit(f"缺少原始文件 {name}，请完整解压仓库。")

    if source == target.resolve():
        print("已在技能目录中，无需重复安装。")
        return
    try:
        target.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        sys.exit(f"已保留原安装 {target}。更新前请先将旧版备份到技能目录之外。")
    try:
        for name in FILES:
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, target / name)
    except OSError:
        shutil.rmtree(target)
        raise
    print(f"已安装到 {target}。打开 Codex 新会话，输入 $gongzhonghao-paiban 即可调用。")


if __name__ == "__main__":
    main()
