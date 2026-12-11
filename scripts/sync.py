#!/usr/bin/env python3
"""同步两个抖音账号的收藏到 data/account1.json / data/account2.json。

用法: python3 scripts/sync.py [--dry-run]
账号一用 douyin-open-cli 默认登录态；账号二用 DOUYIN_OPEN_CLI_AUTH_DIR=~/workspace/douyin-open-cli/auth2。
与现有 JSON 按视频链接对比：新增的加入（按标题关键词归类），取消收藏的删掉，
已有的保留原分类并刷新封面链接。登录失效时报错并提示重新扫码（退出码 2）。

顺序约定：CLI user favorites 返回顺序即抖音收藏列表顺序（最近收藏在前，
Cursor 为收藏时间微秒分页边界；接口不返回单条收藏时间）。数据文件 items
严格保留该返回顺序，页面默认按此顺序显示，不按视频发布时间重排。
每条的日期字段是视频发布时间（CreateTime），仅供年月过滤/热力条使用，
与收藏顺序无关。
"""
import argparse, datetime, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = os.path.expanduser("~/workspace/douyin-open-cli/bin/douyin-open-cli")
AUTH2 = os.path.expanduser("~/workspace/douyin-open-cli/auth2")

CATS = ["生活碎片与其他","学习与成长","AI 工具与教程","考公考编","情感与恋爱","求职与职场",
        "穿搭与变美","家居与好物","宠物萌宠","文字与治愈","美食做饭","影视与娱乐",
        "财经与商业","数码与科技","旅行出行","生活妙招"]

# 关键词 -> 分类下标，靠前的优先；都不命中归 0（生活碎片与其他）
KEYWORDS = [
    (2, ["ai","人工智能","chatgpt","claude","gpt","大模型","智能体","agent","提示词","midjourney","aigc"]),
    (3, ["考公","考编","公务员","事业编","行测","申论","国考","省考","编制"]),
    (12, ["股票","基金","理财","财经","投资","保险","百万医疗","医保","商业","创业赚钱","副业"]),
    (7, ["装修","家居","好物","收纳","家具","家电","软装","户型","全屋","阳台","卧室","客厅","厨房","卫生间","沙发","柜","床","房子","新房","入住","瓷砖","水电","吊顶","窗帘","灯具"]),
    (14, ["旅行","旅游","酒店","民宿","景点","自驾","露营","海岛","打卡","出行","机票","高铁","度假","古镇","海边","山顶","徒步"]),
    (6, ["穿搭","变美","化妆","护肤","发型","美甲","ootd","显瘦","妆容","口红","防晒","裙","鞋","包包","衣服","外套","卫衣","裤","耳环","项链"]),
    (8, ["猫","狗","宠物","萌宠","猫咪","狗狗","仓鼠","鹦鹉"]),
    (10, ["美食","做饭","菜谱","烹饪","烘焙","家常菜","小吃","食谱","好吃","餐厅","火锅","烧烤","奶茶","咖啡","甜品","面条","饺子","炒"]),
    (11, ["电影","电视剧","综艺","影视","动漫","追剧","影评","明星","演唱会","音乐","歌曲","唱歌","舞蹈","游戏","电竞","直播","搞笑","段子"]),
    (13, ["手机","电脑","数码","科技","iphone","芯片","硬件","嵌入式","编程","代码","github","软件"]),
    (5, ["求职","职场","面试","简历","工作","跳槽","offer","产品经理","运营"]),
    (1, ["学习","考研","英语","读书","成长","自律","效率","笔记","考试","阅读","方法","思维","认知"]),
    (4, ["恋爱","情感","情侣","分手","婚姻","女朋友","男朋友","表白","喜欢你","想你","爱情","暧昧"]),
    (9, ["治愈","文字","文案","手写","语录","遗憾","温柔","晚安","早安","诗"]),
    (15, ["妙招","技巧生活","小窍门","清洁","去污","省钱妙招"]),
]

def categorize(title):
    t = (title or "").lower()
    for idx, kws in KEYWORDS:
        if any(k in t for k in kws):
            return idx
    return 0

def pull(auth_dir=None):
    env = dict(os.environ)
    if auth_dir:
        env["DOUYIN_OPEN_CLI_AUTH_DIR"] = auth_dir
    items, max_time = [], None
    for _ in range(80):
        cmd = [CLI, "user", "favorites", "--count", "30"]
        if max_time:
            cmd += ["--max-time", str(max_time)]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        try:
            payload = json.loads(r.stdout)
            data = payload["data"]["data"]
        except Exception:
            raise SystemExit(f"拉取失败（可能登录失效，请重新扫码登录）: {r.stdout[:300]} {r.stderr[:200]}")
        if payload.get("ok") is False or data is None:
            raise SystemExit(f"拉取失败（可能登录失效，请重新扫码登录）: {r.stdout[:300]}")
        for it in data.get("Items") or []:
            b = it["ItemInfo"]["BaseInfo"]
            cover = ((it["ItemInfo"].get("VideoInfo") or {}).get("Cover") or {}).get("UrlList") or [""]
            author = ""
            for u in (it.get("RelatedUserInfo") or {}).values():
                bi = u.get("BaseInfo") or {}
                if bi.get("OpenId") == b.get("OpenUserId"):
                    author = bi.get("Nickname", "")
            date = datetime.datetime.fromtimestamp(b["CreateTime"]).strftime("%Y-%m-%d")
            items.append([categorize(b.get("Desc", "")), b.get("Desc", ""), author, date,
                          f"https://www.iesdouyin.com/share/video/{b['Id']}", cover[0]])
        if not data.get("HasMore"):
            break
        max_time = data["Cursor"]
    return items

def sync_account(name, path, auth_dir, dry_run):
    old = []
    if os.path.exists(path):
        old = json.load(open(path, encoding="utf-8")).get("items", [])
    old_by_link = {it[4]: it for it in old}
    fresh = pull(auth_dir)
    fresh_links = {it[4] for it in fresh}
    added = [it for it in fresh if it[4] not in old_by_link]
    removed = [it for it in old if it[4] not in fresh_links]
    merged = []
    for it in fresh:  # 保持抖音返回顺序（新收藏在前）
        if it[4] in old_by_link:
            kept = list(old_by_link[it[4]])
            kept[5] = it[5]  # 刷新封面签名链接
            merged.append(kept)
        else:
            merged.append(it)
    counts = [0] * len(CATS)
    for it in merged:
        counts[it[0]] += 1
    if not dry_run:
        json.dump({"cats": [[CATS[i], counts[i]] for i in range(len(CATS))], "items": merged},
                  open(path, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{name}: 共 {len(merged)} 条，新增 {len(added)}，删除 {len(removed)}" + ("（dry-run，未写入）" if dry_run else ""))
    return len(added), len(removed)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    try:
        a1 = sync_account("账号一", os.path.join(ROOT, "data/account1.json"), None, args.dry_run)
        a2 = sync_account("账号二", os.path.join(ROOT, "data/account2.json"), AUTH2, args.dry_run)
    except SystemExit as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)
    print(f"同步完成：新增 {a1[0]+a2[0]}，删除 {a1[1]+a2[1]}")

if __name__ == "__main__":
    main()
