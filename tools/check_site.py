#!/usr/bin/env python3
"""提交前检查 My own room 仓库：敏感信息、外链资源、本地资源是否齐全。"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

FORBIDDEN_PATTERNS = [
    (r"service_role\s*[:=]", "疑似 service_role 密钥"),
    (r"https://[a-z0-9]+\.supabase\.co/[^\s'\"`]*[?&](apikey|token)=", "疑似带密钥的 Supabase 请求地址"),
    (r"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}", "疑似 JWT 密钥"),
    (r"postgres(ql)?://[^\s'\"`]+", "疑似数据库连接串"),
]

EXTERNAL_MEDIA = re.compile(r"https?://(?:media\.doubao\.com|aka\.doubaocdn\.com)")


def main() -> int:
    if not INDEX.exists():
        print("缺少 index.html")
        return 1
    html = INDEX.read_text(encoding="utf-8")
    errors: list[str] = []

    for pat, label in FORBIDDEN_PATTERNS:
        if re.search(pat, html):
            errors.append(f"敏感内容：{label}")

    if EXTERNAL_MEDIA.search(html):
        errors.append("index.html 里仍有旧图床外链（media.doubao.com / aka.doubaocdn.com）")

    # 本地 assets 引用是否存在
    assets = set(re.findall(r"assets/[A-Za-z0-9_./-]+\.(?:png|jpe?g|webp|gif|svg|woff2?|ttf|otf|mp4|webm|css|js)", html))
    for rel in sorted(assets):
        if not (ROOT / rel).is_file():
            errors.append(f"缺少本地资源：{rel}")

    # 逐个提取内联脚本做语法检查（需要本机有 node）
    scripts = [
        m.group(1) for m in re.finditer(r"<script(?:\s[^>]*)?>([\s\S]*?)</script>", html, re.I)
        if m.group(1).strip()
    ]
    if not scripts:
        errors.append("找不到内联脚本")
    for idx, code in enumerate(scripts, 1):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(code)
            js_path = f.name
        try:
            r = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
            if r.returncode != 0:
                errors.append(f"JS 语法检查失败（第 {idx} 段脚本）：\n" + (r.stderr or r.stdout).strip())
        except FileNotFoundError:
            print("提示：未安装 node，跳过 JS 语法检查")
        finally:
            Path(js_path).unlink(missing_ok=True)

    # 备份 JSON 不应出现在仓库目录
    for p in ROOT.rglob("*"):
        if ".git" in p.parts:
            continue
        if p.is_file() and p.suffix.lower() == ".json" and ".vscode" not in p.parts:
            errors.append(f"仓库里出现 JSON 文件，确认不是个人备份：{p.relative_to(ROOT)}")

    if errors:
        print("检查未通过：")
        for e in errors:
            print(" -", e)
        return 1
    print("检查通过：脚本语法正常，本地资源齐全，未发现外链图床与敏感密钥。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
