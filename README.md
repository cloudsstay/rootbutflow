# My own room

私人日记 / 档案 / 书摘网页。纯静态单页应用，无构建步骤：

- `index.html`：整个应用（HTML + CSS + JS 都在这一个文件里）
- `assets/fonts/`：汇文明朝体子集
- `assets/media/`：封面与图片素材
- `tools/check_site.py`：提交前的本地检查脚本
- `docs/维护流程.md`：部署、更新、同步与备份的日常流程

> 仓库里只有网页代码和公开封面素材，不包含任何日记正文、图片原图、登录密码或同步口令。个人数据保存在浏览器本地与 Supabase 云端，登录并连接云同步后会自动拉回。

## 部署（GitHub Pages）

1. 把本仓库推送到 GitHub 的 `main` 分支。
2. 仓库 `Settings → Pages`：`Source` 选 `Deploy from a branch`，分支选 `main`，目录选 `/ (root)`，保存。
3. 等一两分钟，访问 `https://cloudsstay.github.io/rootbutflow/`。

说明：GitHub Free 的 Pages 要求仓库为 Public（Private 仓库想开 Pages 需要 Pro / 学生包，或改用 Cloudflare Pages 接私有仓库）。本仓库不含密钥和日记，Public 只意味着源码可见，网页本身本来就是公开可访问的静态页面。

## 连接 Supabase 云同步

1. 打开新网址 → `同步`（`#/data`）→ 填写 Supabase Project URL、anon public key、登录邮箱、登录密码、同步口令。
2. 如果新建了 Supabase 项目，先在 Supabase SQL Editor 里执行页面里「复制 SQL」的建表与 RLS 语句。
3. 换新域名后，到 Supabase `Authentication → URL Configuration` 把 Site URL 改成新网址，并把新网址加进 Redirect URLs。
4. 点「连接并启用」，本机会用同步口令解密云端数据并自动合并；旧封面地址会在运行时映射到 `assets/media/` 下的本地文件，再随下一次同步写回云端。

`anon public key` 本来就可以放在前端；`service_role` 密钥、数据库密码、同步口令、登录密码、备份 JSON 绝对不要提交到仓库。

## 后续怎么改

- 小改文字 / 样式：直接在 GitHub 网页打开 `index.html` 编辑并提交，Pages 会自动更新；或在本地改完 `git push`。
- 大改：本地 clone 后修改，先跑 `python tools/check_site.py`，再提交推送。
- 每次改完等 1–2 分钟刷新线上页面（必要时强制刷新清缓存）。
- 旧的豆包链接先保留，等新网址登录、同步、图片、备份导入都测过一遍再停用。

详细步骤见 [docs/维护流程.md](docs/维护流程.md)。
