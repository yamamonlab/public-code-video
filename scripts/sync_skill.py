#!/usr/bin/env python3
"""スキルの正本（skills/）を、各エージェントが探す場所に写す。

  .agents/skills/  Codex、Antigravity など
  .claude/skills/  Claude Code（正本への相対リンク）
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    for skill in sorted((ROOT / 'skills').iterdir()):
        alias = ROOT / '.claude/skills' / skill.name
        target = Path('../../skills') / skill.name
        if not alias.is_symlink() or alias.readlink() != target:
            raise ValueError(f'{alias.name} の相対リンクを確認してください')
        dst = ROOT / '.agents/skills' / skill.name
        dst.mkdir(parents=True, exist_ok=True)
        for f in skill.iterdir():
            shutil.copy(f, dst / f.name)
        print(f'OK  {dst.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
