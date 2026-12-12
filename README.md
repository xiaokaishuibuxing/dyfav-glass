# 收藏

两个抖音账号的收藏夹，共 1,578 条。Apple 官网主题，液态玻璃控件。

**打开：** https://xiaokaishuibuxing.github.io/dyfav-glass/

Safari 打开后分享 → 添加到主屏幕，就是一个全屏 App，图标是猫趴柴犬。

## 功能

- 账号一 / 账号二 / 全部合并切换，按收藏位置顺序排列
- 类目精简 +「更多」面板，逐月精确过滤 + 月份热力条
- 顶部极简，与底部搜索胶囊相反联动：上滑顶部展示、底部收缩；下滑顶部收起、底部展开
- 按钮半透明液态玻璃，按下弹簧膨胀
- 随机播放、记住上次位置、长按预览、作者墙、捏合换密度、滑动边框、对侧定位条（实时换边）
- 搜索历史、看过标记、回顶部、深色模式
- 每日自动同步收藏的增删
- 当前版本 v24

## 结构

- `index.html` — 页面（无构建，fetch 加载数据）
- `data/account1.json` / `data/account2.json` — 收藏数据，每日同步覆盖，勿手改
- `manifest.json` / `apple-touch-icon.png` / `icon-*.png` / `icon.svg` — 主屏幕图标
- `AGENTS.md` — agent 协作说明

## 本地运行

```sh
python3 -m http.server 8000
# 打开 http://localhost:8000
```
