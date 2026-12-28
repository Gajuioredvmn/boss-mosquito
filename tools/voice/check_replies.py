"""驗證回嘴及場景音在瀏覽器使用的時碼。從任一目錄執行，需 NumPy 與 ffmpeg。"""
import ast
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RATE = 32_000
ACTORS = set("zz bus sing boss loud uncle aunt top".split())
TAGS = set("tap hard chain left right high low repeat bruise late again rare free multi win lose".split())


def check(value, name, detail):
    if not value:
        raise ValueError(f"{name} — {detail}")


def decode(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-xerror", "-i", str(path),
        "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"
    ])
    sound = np.frombuffer(raw, dtype="<f4")
    check(np.isfinite(sound).all() and np.abs(sound).max() < 1, path.name, "音訊溢位")
    first = np.flatnonzero(np.abs(sound[:RATE // 4]) > .2)
    check(len(first) and abs(first[0] - RATE // 10) <= 5, path.name, "缺少 0.1 秒的定位音")
    marker = sound[RATE // 10:RATE // 10 + 320]
    check(np.argmax(np.abs(np.fft.rfft(marker))) == 10, path.name, "定位音應為 1 kHz")
    return sound


def clip(sound, start, duration, name):
    a, b = round(RATE * start), round(RATE * (start + duration))
    check(start >= .29 and a < b <= len(sound), name, "時碼超出音檔")
    samples = sound[a:b]
    check(samples.std() > .003, name, "空白音訊")
    return samples


def han(text):
    return re.sub(r"[^一-鿿]", "", text)


def check_lips(text, encoded, duration, alphabet, n_finals, name):
    check(len(encoded) == 4 * len(han(text)), name, "嘴型數量與字數不符")
    start = 0
    for i in range(0, len(encoded), 4):
        delta, length, initial, final = encoded[i:i + 4]
        check(initial in "mfrsdg", name, "未知聲母")
        check(0 <= alphabet.find(final) < n_finals, name, "未知韻母")
        check(delta in alphabet and alphabet.find(length) > 0, name, "錯誤的嘴型時碼")
        start += alphabet.index(delta)
        end = start + alphabet.index(length)
        check(start * .02 < duration and end * .02 <= duration + .04, name, "嘴型超時")


def check_actor(key, rows, reactions, encounters, taunts, banter, heckle, scorn, antics, facade, folder, alphabet, n_finals, seen):
    ids = {row[0] for row in rows}
    check(len(rows) == len(ids) == 200 and ids == set(range(200)), key, "編號應從 0 到 199")
    check({row[1] for row in rows} == TAGS, key, "情境分類不完整")
    expected = Counter(cry=10, diz=8, early=2, late=2, wrong=2, fool=2, push=2, hurt=2, last=2, chain=4)
    check(Counter(row[0] for row in reactions) == expected, key, "第 9 包情境或句數有誤")
    new = Counter(early=4, late=4, wrong=4, fool=4, push=4, hurt=4, last=4,
                  learn=2, answer=2, brow=3, deny=2, arc=5, secret=2)
    check(Counter(row[0] for row in encounters) == new, key, "第 10 包情境或句數有誤")
    taunt_counts = Counter(boast=3, flip=3, pose=2, high=2, low=2, left=2, right=2)
    check(Counter(row[0] for row in taunts) == taunt_counts, key, "第 11 包情境或句數有誤")
    situations = Counter(grudge=1, same=1, bait=2, echo=2, miss=1, run=1, perfect=1, comeback=1, clean=1, habit=1)
    check(Counter(row[0] for row in banter) == situations, key, "第 12 包情境或句數有誤")
    branches = Counter(lead=2, pivot=2, finish=2, feed=2, dare=2, review=4)
    check(Counter(row[0] for row in heckle) == branches, key, "第 13 包情境或句數有誤")
    check(all(len(row) == 6 for row in heckle), key, "第 13 包配音欄位有誤")
    check(all(row[1].endswith("…") for row in heckle if row[0] == "lead"), key, "改口前半句缺少停頓")
    scorn_counts = Counter(sorry=2, sneer=2, crack=2, cuff=2)
    check(Counter(row[0] for row in scorn) == scorn_counts, key, "第 14 包情境或句數有誤")
    check(all(len(row) == 6 for row in scorn), key, "第 14 包配音欄位有誤")
    antics_counts = Counter(gain=2, daze=2, bluff=2, haunt=2)
    check(Counter(row[0] for row in antics) == antics_counts, key, "第 15 包情境或句數有誤")
    check(all(len(row) == 6 for row in antics), key, "第 15 包配音欄位有誤")
    facade_counts = Counter(aside=2, primp=1, spin=2, clean=2, seal=1)
    check(Counter(row[0] for row in facade) == facade_counts, key, "第 16 包情境或句數有誤")
    check(all(len(row) == 6 for row in facade), key, "第 16 包配音欄位有誤")
    for part, extra in ((9, reactions), (10, encounters), (11, taunts), (12, banter), (13, heckle), (14, scorn), (15, antics), (16, facade)):
        check(all(row[2] // 1000 == part for row in extra), key, f"第 {part} 包音檔位置錯誤")
    for row in taunts + banter:
        check(len(row) in (6, 7), key, "第 11 或 12 包配音欄位有誤")
        if len(row) == 7:
            kind, text, _, duration, lips, _, start = row
            parts = re.split("[，？]", text, maxsplit=1)
            check(kind in ("pose", "flip", "echo", "perfect", "habit") and len(parts) == 2, text, "短版需要兩段")
            split = len(han(parts[0])) * 4
            first = sum(alphabet.index(c) for c in lips[:split+1:4]) * .02
            check(0 < start <= first < duration, text, "短版起點超出範圍")
    groups = defaultdict(list)
    for number, tag, text, at, duration, lips, acting in rows + [[None, *r[:6]] for r in reactions + encounters + taunts + banter + heckle + scorn + antics + facade]:
        name = f"{key} {tag} {text}"
        if number is not None:
            check((tag == "rare") == (86 <= number <= 91), name, "彩蛋貼紙對應錯誤")
            check(5 <= at // 1000 <= 8, name, "一般回嘴應在第 5 到 8 包")
        check(han(text) and han(text) not in seen, name, "重複或空白台詞")
        seen.add(han(text))
        check_lips(text, lips, duration, alphabet, n_finals, name)
        parts = re.findall(r"[^，。！？]+[，。！？]*", text)
        extra = {"boss": "E", "uncle": "F", "bus": "GH", "sing": "I"}.get(key, "")
        check(len(acting) == len(parts), name, "台詞分段和表情數量不同")
        check(re.fullmatch(f"[a-zA-D{extra}]+", acting), name, "有其他角色專用的表情")
        groups[int(at // 1000)].append((at % 1000, duration, name))
    check(set(groups) == {5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16}, key, "音檔編號錯誤")
    for part, intervals in sorted(groups.items()):
        sound = decode(folder / f"{key}{part}.mp3")
        prev = None
        for start, duration, name in sorted(intervals):
            if prev is not None:
                check(start - prev >= .13, name, "配音區間重疊或間隔不足")
            samples = clip(sound, start, duration, name)
            check(.03 < samples.std() < .26, name, "回嘴音量異常")
            prev = start + duration
        check(.12 < len(sound) / RATE - prev < .21, key, f"第 {part} 包尾端長度錯誤")


def check_room(key, cues, path):
    music_start, music_dur, ambient_start, ambient_dur = cues
    check(music_start + music_dur + .15 < ambient_start, key, "音樂與環境音時碼重疊")
    sound = decode(path)
    for start, duration in [(music_start, music_dur), (ambient_start, ambient_dur)]:
        part = clip(sound, start, duration, path.name)
        jump = abs(part[0] - part[-1])
        check(jump < 1.3 * np.percentile(np.abs(np.diff(part)), 99.99), key, "循環接點突波")


def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    folder = ROOT / "v" / re.search(r'const VV="(\d+)"', src)[1]
    manifest = re.search(r'replyURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    extra = re.search(r'reactionURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    reactions = json.loads((folder / extra).read_text(encoding="utf-8"))
    new = re.search(r'encounterURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    encounters = json.loads((folder / new).read_text(encoding="utf-8"))
    taunt_file = re.search(r'tauntURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    taunts = json.loads((folder / taunt_file).read_text(encoding="utf-8"))
    banter_file = re.search(r'banterURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    banter = json.loads((folder / banter_file).read_text(encoding="utf-8"))
    heckle_file = re.search(r'heckleURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    heckle = json.loads((folder / heckle_file).read_text(encoding="utf-8"))
    scorn_file = re.search(r'scornURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    scorn = json.loads((folder / scorn_file).read_text(encoding="utf-8"))
    antics_file = re.search(r'anticsURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    antics = json.loads((folder / antics_file).read_text(encoding="utf-8"))
    facade_file = re.search(r'facadeURL=`v/\$\{VV\}/([\w.-]+)`', src)[1]
    facade = json.loads((folder / facade_file).read_text(encoding="utf-8"))
    suffix = re.search(r'roomURL=k=>`v/\$\{VV\}/scene-\$\{k\}(\d+\.mp3)`', src)[1]
    alphabet = re.search(r'const VC="([^"]+)"', src)[1]
    n_finals = len(ast.literal_eval(re.search(r'MFN=(\[.*?\])', src)[1]))
    original = src[src.index("const VV="):src.index("const vd=")]
    seen = {han(s) for s in re.findall(r"\['([^'\n]*)',\d", original)}
    check(len(seen) > 1000, "VX", "請檢查原配音格式")
    book = json.loads((folder / manifest).read_text(encoding="utf-8"))
    rooms = json.JSONDecoder().raw_decode(src.split("const roomCues=", 1)[1])[0]
    check(set(book) == set(reactions) == set(encounters) == set(taunts) == set(banter) == set(heckle) == set(scorn) == set(antics) == set(facade) == set(rooms) == ACTORS, manifest, "八位對手應各有一套回嘴和場景音")
    for key in sorted(ACTORS):
        check_actor(key, book[key], reactions[key], encounters[key], taunts[key], banter[key], heckle[key], scorn[key], antics[key], facade[key], folder, alphabet, n_finals, seen)
        check_room(key, rooms[key], folder / f"scene-{key}{suffix}")
        print(key, "200 句回嘴、146 句情境反應、2 段場景循環通過檢查")


if __name__ == "__main__":
    main()
