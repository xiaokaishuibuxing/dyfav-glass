# 抖音收藏 · 液态玻璃

两个抖音账号的收藏夹，液态玻璃 + Claude 暖米白风格。账号一 / 账号二 / 全部合并可切换，
分类、逐月过滤、搜索、时光机、长按预览、作者墙、捏合换密度都在。

## 结构

- `index.html` — 页面（无构建，fetch 加载数据）
- `data/account1.json` / `data/account2.json` — 全量收藏（分类 + 条目）
- `scripts/sync.py` — 每日同步脚本

## 每日自动同步

每晚 22:00 的定时任务会先运行同步再推送精选：

```sh
python3 scripts/sync.py            # 拉两个账号收藏，与现有 JSON 对比增删并更新
python3 scripts/sync.py --dry-run  # 只报告新增/删除条数，不写入
```

账号一用 douyin-open-cli 默认登录态，账号二用
`DOUYIN_OPEN_CLI_AUTH_DIR=~/workspace/douyin-open-cli/auth2`。
登录失效时脚本报错提示重新扫码。同步后把 `data/*.json` 提交推送，GitHub Pages 自动更新。

## 本地运行

```sh
python3 -m http.server 8000
# 打开 http://localhost:8000
```

（直接双击打开 index.html 时浏览器会拦截 fetch 数据文件，请用上面的本地服务器或 GitHub Pages。）

## GitHub Pages

仓库 Settings → Pages → Source 选 `main` 分支根目录即可。
