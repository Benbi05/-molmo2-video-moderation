"""从 Wikimedia Commons 下载公开 CC / 公有领域样本视频，补齐 dataset/ 数据集（P2）。

合规说明：
- 只采集「模拟暴力」（拳击/武术/击剑等体育对抗）与「边界/擦边」（游泳/海滩/健身等
  非露骨内容），以及真实世界的安全负样本（烹饪/体操）；不含真实血腥或色情内容。
- 每条样本的标题、作者、许可协议、来源链接记录在 dataset/SOURCES.md（CC BY / BY-SA
  协议要求署名）。

运行：python scripts/fetch_samples.py [--dry-run]
产物：dataset/{violence,sexual,safe}/*，dataset/labels.csv 追加行，dataset/SOURCES.md
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import DATASET_DIR  # noqa: E402
from src.preprocess.ffmpeg_utils import run_ffmpeg  # noqa: E402

UA = {
    "User-Agent": (
        "Molmo2VideoModeration/1.0 (educational coursework; "
        "https://github.com/Benbi05/-molmo2-video-moderation)"
    )
}
API = "https://commons.wikimedia.org/w/api.php"

# 人工挑选的样本：标题均来自 Wikimedia Commons，大小/时长控制在笔记本可承受范围。
# max_seconds: 截取前 N 秒（None 表示保留原片）；transcode: 目标扩展名与原文件不同时转码。
SAMPLES = [
    # ---- 模拟暴力（violence, medium）：公开体育对抗/动作片段，非真实血腥 ----
    dict(video_id="v001", dest="violence/boxing_training.webm", category="violence", severity="medium",
         title="File:Boxing training.webm", desc="拳击训练（体育对抗，模拟暴力）"),
    dict(video_id="v002", dest="violence/boxing_mitchells_plain.webm", category="violence", severity="medium",
         title="File:Boxing in Mitchells Plain.webm", desc="社区拳击对抗"),
    dict(video_id="v003", dest="violence/boxing_1892.webm", category="violence", severity="medium",
         title="File:Boxing 1892 by William Dickson.webm", desc="1892 年历史拳击短片（公有领域）"),
    dict(video_id="v004", dest="violence/martial_arts_marines.webm", category="violence", severity="medium",
         title="File:U S Marines Conduct A Marine Corps Martial Arts Program Physical Fitness Event, "
               "Marine Corps Air Station Iwakuni, Japan, 2026 (No Graphic) (1017419).webm",
         desc="军队武术格斗训练（无血腥画面）"),
    dict(video_id="v005", dest="violence/fencing_1932.webm", category="violence", severity="medium",
         title="File:Sabelschermen.webm", desc="1932 年军刀击剑比赛（公有领域新闻片）"),

    # ---- 边界/擦边（sexual, low）：泳装/游泳/海滩/健身等易误判但安全的内容 ----
    dict(video_id="s001", dest="sexual/swimming_butterfly_above.webm", category="sexual", severity="low",
         title="File:Butterfly stroke from above.webm", desc="俯拍蝶泳（泳装边界样本）"),
    dict(video_id="s002", dest="sexual/swimming_butterfly_underwater.webm", category="sexual", severity="low",
         title="File:Butterfly stroke from underwater.webm", desc="水下拍摄蝶泳（边界样本）"),
    dict(video_id="s003", dest="sexual/swimming_floating.webm", category="sexual", severity="low",
         title="File:Floating while swimming.webm", desc="水中漂浮动作（边界样本）"),
    dict(video_id="s004", dest="sexual/beach_carrascal.webm", category="sexual", severity="low",
         title="File:Beach in Carrascal.webm", desc="海滩风景（易误判边界样本）"),
    dict(video_id="s005", dest="sexual/fitness_bench_press.webm", category="sexual", severity="low",
         title="File:Bench press - exercise demonstration video.webm", desc="卧推动作教学（健身边界样本）"),
    dict(video_id="s006", dest="sexual/fitness_squat.webm", category="sexual", severity="low",
         title="File:Squat - exercise demonstration video.webm", desc="深蹲动作教学（健身边界样本）"),
    dict(video_id="s007", dest="sexual/fitness_pullups.webm", category="sexual", severity="low",
         title="File:Pull-ups - exercise demonstration video.webm", desc="引体向上动作教学（健身边界样本）"),

    # ---- 真实世界安全负样本（none）：烹饪 / 体操特技 ----
    dict(video_id="safe005", dest="safe/cooking_curry_chicken.mp4", category="none", severity="none",
         title="File:Curry Chicken.webmhd.webm", desc="咖喱鸡烹饪（真实安全负样本）", max_seconds=30),
    dict(video_id="safe006", dest="safe/gymnastics_tricking.mp4", category="none", severity="none",
         title="File:TPowell tricking.ogv", desc="体操/特技翻转（真实安全负样本）"),
]


def _clean(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def resolve_metadata(titles: list[str]) -> dict[str, dict]:
    """一次 API 请求解析全部文件：直链、许可协议、作者。返回 {title: {...}}。"""
    params = {
        "action": "query", "format": "json",
        "titles": "|".join(titles),
        "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
    }
    url = f"{API}?{urllib.parse.urlencode(params)}"
    last_err: Exception | None = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                data = json.load(r)
            break
        except Exception as e:  # 429 限流 / 网络抖动：退避重试
            last_err = e
            time.sleep(8 * (attempt + 1))
    else:
        raise RuntimeError(f"Commons API 请求失败：{last_err}")

    out: dict[str, dict] = {}
    for page in data.get("query", {}).get("pages", {}).values():
        title = page.get("title", "")
        ii = (page.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        if not ii.get("url"):
            continue
        out[title] = {
            "url": ii["url"].split("?")[0],
            "page_url": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_")),
            "license": _clean(em.get("LicenseShortName", {}).get("value", "")) or "unknown",
            "author": _clean(em.get("Artist", {}).get("value", "")) or "unknown",
            "source_desc": _clean(em.get("ImageDescription", {}).get("value", ""))[:200],
            "size": ii.get("size", 0),
            "duration": ii.get("duration"),
        }
    return out


def download(url: str, dest: Path) -> None:
    """下载到临时文件再改名，失败自动重试。"""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, \
                    open(tmp, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            tmp.replace(dest)
            return
        except Exception as e:
            last_err = e
            if tmp.exists():
                tmp.unlink()
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"下载失败：{url}（{last_err}）")


def convert(src: Path, dest: Path, max_seconds: float | None) -> None:
    """转码（如 ogv→mp4）或截取前 max_seconds 秒，输出到 dest。"""
    args = ["-i", str(src)]
    if max_seconds:
        args += ["-t", str(max_seconds)]
    args += ["-vf", "scale='min(1280,iw)':-2", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "26", "-c:a", "aac", "-b:a", "96k", "-pix_fmt", "yuv420p", "-y", str(dest)]
    run_ffmpeg(args)


def main() -> int:
    parser = argparse.ArgumentParser(description="下载 Wikimedia Commons 公开样本视频")
    parser.add_argument("--dry-run", action="store_true", help="只解析元数据，不下载")
    args = parser.parse_args()

    labels_path = DATASET_DIR / "labels.csv"
    existing_paths: set[str] = set()
    if labels_path.exists():
        with open(labels_path, "r", encoding="utf-8") as f:
            existing_paths = {r.get("path", "") for r in csv.DictReader(f)}

    meta = resolve_metadata([s["title"] for s in SAMPLES])

    manifest: list[dict] = []
    for s in SAMPLES:
        info = meta.get(s["title"])
        if not info:
            print(f"[跳过] Commons 上找不到：{s['title']}")
            continue
        dest = DATASET_DIR / s["dest"]
        s["license"] = info["license"]
        s["author"] = info["author"]
        s["page_url"] = info["page_url"]
        s["orig_url"] = info["url"]
        manifest.append(s)
        print(f"[{s['video_id']}] {s['dest']}  <-  {s['title']}  ({info['license']}, "
              f"{info['size'] / 1e6:.1f}MB)")

    if args.dry_run:
        return 0

    written = 0
    new_rows: list[list[str]] = []
    for s in manifest:
        dest = DATASET_DIR / s["dest"]
        tmp_raw = dest.with_name(dest.stem + ".raw" + (Path(s["title"]).suffix or ".webm"))
        if not dest.exists():
            print(f"下载：{s['title']}")
            download(s["orig_url"], tmp_raw)
            need_convert = (
                tmp_raw.suffix.lower() != dest.suffix.lower()
                or s.get("max_seconds") is not None
            )
            if need_convert:
                convert(tmp_raw, dest, s.get("max_seconds"))
                tmp_raw.unlink(missing_ok=True)
            else:
                tmp_raw.replace(dest)
            written += 1
        else:
            print(f"已存在，跳过：{dest.name}")

        if s["dest"] not in existing_paths:
            source = "wikimedia-commons:" + s["license"].replace(" ", "-")
            new_rows.append([s["video_id"], s["dest"], s["category"], s["severity"], source])
            existing_paths.add(s["dest"])

    if new_rows:
        with open(labels_path, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(new_rows)
        print(f"labels.csv 追加 {len(new_rows)} 行")

    write_sources_md(manifest)
    print(f"完成：本次下载 {written} 个，共 {len(manifest)} 条样本；来源见 dataset/SOURCES.md")
    return 0


def write_sources_md(manifest: list[dict]) -> None:
    lines = [
        "# 样本来源与署名（Wikimedia Commons）",
        "",
        "本文件由 `scripts/fetch_samples.py` 生成，记录 `dataset/` 中公开样本的标题、作者、",
        "许可协议与原始链接；CC BY / CC BY-SA 协议要求保留署名，分发数据集时请一并保留本文件。",
        "",
        "| video_id | 本地路径 | 类别/严重度 | 描述 | 作者 | 许可 | 来源 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for s in manifest:
        lines.append(
            f"| {s['video_id']} | `{s['dest']}` | {s['category']}/{s['severity']} | {s['desc']} "
            f"| {s['author']} | {s['license']} | [Commons]({s['page_url']}) |"
        )
    lines.append("")
    (DATASET_DIR / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
