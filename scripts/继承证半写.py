#!/usr/bin/env python3
"""继承证半写：清半写袋残留，拉起后禁假已继。

用法（后端容器/venv 内）：
    python scripts/继承证半写.py

做法：造正证 -> 造砍半证 -> 清残 -> 复核；只从 mask_inherit_torn 半写袋取缺列样本，
正例袋 mask_inherit_ok 不混入。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.db import 连接, 库路径, 预置目录  # noqa: E402
from app.modules import 掩码继承, 析钉栈  # noqa: E402


def 重置():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def 半写袋缺列() -> list[str]:
    路径 = Path(预置目录) / 掩码继承.半写袋目录名 / f"{掩码继承.半写袋目录名}.json"
    包 = json.loads(路径.read_text(encoding="utf-8"))
    return [s.get("缺列", "世代") for s in 包.get("样本", []) if s.get("类型") == "半写"]


def 主线() -> dict:
    c = 连接()
    缺列集 = 半写袋缺列() or ["世代"]
    正 = 掩码继承.子键回填(c, "svc.local", "api.edge")
    半 = [掩码继承.半写继承证(c, "svc.local", "api.edge", 缺列=列) for 列 in 缺列集]
    前 = 掩码继承.取态(c, "svc.local", "api.edge")
    清 = 掩码继承.清残(c)
    后 = 掩码继承.取态(c, "svc.local", "api.edge")
    残活 = c.execute(
        "SELECT COUNT(*) FROM 继承证 WHERE 态='活' AND (世代 IS NULL OR 新摘要='' OR 落法='')"
    ).fetchone()[0]
    结果 = {
        "正证": 正.get("证号"),
        "半写证": [x.get("证号") for x in 半],
        "清前掩继态": 前["掩继态"],
        "已清残": 清["已清残"],
        "清后掩继态": 后["掩继态"],
        "残活证": 残活,
        "禁假已继": 残活 == 0 and 后["掩继态"] != "空",
    }
    结果["ok"] = bool(结果["禁假已继"])
    c.close()
    return 结果


if __name__ == "__main__":
    重置()
    r = 主线()
    print(json.dumps(r, ensure_ascii=False, indent=2))
    raise SystemExit(0 if r["ok"] else 1)
