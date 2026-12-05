#!/usr/bin/env python3
"""父子掩码交错：一线程改父掩，一线程灌子回填，验收只留新世代。

用法（后端容器/venv 内）：
    python scripts/父子掩码交错.py [轮数]

线程A 反复 父掩改写（世代+1），线程B 反复 子键回填；两者同窗失败闭。
收口后校验：活子格世代 == 父键现行世代，无旧世代活证残留。
"""
from __future__ import annotations

import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.db import 连接, 库路径  # noqa: E402
from app.modules import 掩码继承, 析钉栈  # noqa: E402


def 重置():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def 主线(轮数: int) -> dict:
    停 = threading.Event()
    败 = []
    统计 = {"父改": 0, "子填": 0, "子同窗闭": 0}

    def 改父():
        while not 停.is_set():
            c = 连接()
            try:
                r = 掩码继承.父掩改写(c, "svc.local", "掩-交")
                if r["ok"]:
                    统计["父改"] += 1
            except Exception as e:  # noqa: BLE001
                败.append(f"父:{e}")
            finally:
                c.close()

    def 灌子():
        while not 停.is_set():
            c = 连接()
            try:
                r = 掩码继承.子键回填(c, "svc.local", "api.edge")
                if r["ok"]:
                    统计["子填"] += 1
                elif r["错码"] == "父掩同窗闭":
                    统计["子同窗闭"] += 1
            except Exception as e:  # noqa: BLE001
                败.append(f"子:{e}")
            finally:
                c.close()

    a = threading.Thread(target=改父)
    b = threading.Thread(target=灌子)
    a.start()
    b.start()
    for _ in range(轮数):
        time.sleep(0.01)
    停.set()
    a.join()
    b.join()

    c = 连接()
    # 收口后回灌一次，必须吃到父键现行世代
    收 = 掩码继承.子键回填(c, "svc.local", "api.edge")
    父 = 掩码继承._取父(c, "svc.local")
    活子格 = c.execute(
        "SELECT 掩码世代 FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchall()
    旧活证 = c.execute(
        "SELECT COUNT(*) FROM 继承证 WHERE 子键='api.edge' AND 态='活' AND 世代<?",
        (父["世代"],),
    ).fetchone()[0]
    结果 = {
        "父现行世代": 父["世代"],
        "收口回填": 收.get("世代"),
        "活子格世代": sorted({int(r["掩码世代"]) for r in 活子格}),
        "旧活证残留": 旧活证,
        "统计": 统计,
        "错": 败[:5],
    }
    只留新世代 = (
        bool(活子格)
        and all(g == 父["世代"] for g in 结果["活子格世代"])
        and 旧活证 == 0
        and 收.get("ok")
        and 收.get("世代") == 父["世代"]
    )
    结果["只留新世代"] = 只留新世代
    结果["ok"] = bool(只留新世代 and not 败)
    c.close()
    return 结果


if __name__ == "__main__":
    轮数 = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    重置()
    r = 主线(轮数)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    raise SystemExit(0 if r["ok"] else 1)
