# 抖音收藏 · 液态玻璃

两个抖音账号的收藏夹，液态玻璃 + Claude 暖米白风格。账号一 / 账号二 / 全部合并可切换，
分类、逐月过滤、搜索、时光机、长按预览、作者墙、捏合换密度都在。

## 结构

- `index.html` — 页面（无构建，fetch 加载数据）
- `data/account1.json` / `data/account2.json` — 全量收藏（分类 + 条目）

## 本地运行

```sh
python3 -m http.server 8000
# 打开 http://localhost:8000
```

（直接双击打开 index.html 时浏览器会拦截 fetch 数据文件，请用上面的本地服务器或 GitHub Pages。）

## GitHub Pages

仓库 Settings → Pages → Source 选 `main` 分支根目录即可。
