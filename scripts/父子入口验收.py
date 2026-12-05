#!/usr/bin/env python3
"""父子入口现场验收：按 06-mask-inherit 主键过滤样张，字节摘要不得漂。

用法（后端容器/venv 内）：
    python scripts/父子入口验收.py

只验 06-mask-inherit：
1. 样张全部带主键 06-mask-inherit；
2. 正例袋的摘要字节在回填前后不漂；
3. 半写袋缺列样回填后禁假已继；
4. 邻串样回翻必须红。
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.db import 连接, 库路径, 预置目录  # noqa: E402
from app.modules import 掩码继承, 析钉栈  # noqa: E402

主键 = "06-mask-inherit"


def 重置():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def _摘要(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def 主线() -> dict:
    c = 连接()
    错 = []

    样 = c.execute(
        "SELECT * FROM 掩码继承样 WHERE 主键=?", (主键,)
    ).fetchall()
    if not 样:
        错.append("未见 06-mask-inherit 样张")
    外主键 = c.execute(
        "SELECT COUNT(*) FROM 掩码继承样 WHERE 主键<>?", (主键,)
    ).fetchone()[0]
    if 外主键:
        错.append(f"混入外主键样张 {外主键}")

    # 正例：摘要字节不得漂
    正例 = [s for s in 样 if s["类型"] == "正例"]
    漂 = []
    for s in 正例:
        r = 掩码继承.子键回填(c, s["父键"], s["子键"])
        if not r.get("ok"):
            错.append(f"{s['样号']}回填未绿:{r.get('错码')}")
            continue
        期 = s["摘要"] or _摘要(r["摘要"])
        if r["摘要"] != 期:
            漂.append({"样号": s["样号"], "期": 期, "实": r["摘要"]})

    # 半写：砍半后态回空
    半写回空 = True
    for s in [x for x in 样 if x["类型"] == "半写"]:
        掩码继承.半写继承证(c, s["父键"], s["子键"], s["缺列"] or "世代")
        态 = 掩码继承.取态(c, s["父键"], s["子键"])
        if 态["掩继态"] != "空":
            半写回空 = False
            错.append(f"{s['样号']}砍半后未回空")

    # 邻串：回翻必须红
    邻串红 = True
    for s in [x for x in 样 if x["类型"] == "邻串"]:
        r = 掩码继承.样张回翻(c, s["样号"])
        if r.get("错码") != "邻父子串":
            邻串红 = False
            错.append(f"{s['样号']}邻串未红:{r.get('错码')}")

    结果 = {
        "主键": 主键,
        "样张数": len(样),
        "正例": len(正例),
        "半写回空": 半写回空,
        "邻串红": 邻串红,
        "摘要漂": 漂,
        "字节摘要不漂": not 漂,
        "错": 错,
    }
    结果["ok"] = bool(not 错 and not 漂 and 半写回空 and 邻串红 and 样)
    c.close()
    return 结果


if __name__ == "__main__":
    重置()
    r = 主线()
    print(json.dumps(r, ensure_ascii=False, indent=2))
    raise SystemExit(0 if r["ok"] else 1)
