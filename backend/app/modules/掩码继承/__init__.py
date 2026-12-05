"""父子掩码继承：父键行内钉现行世代，子键回填旁贴继承证；无证不吃旧掩。

切口只咬父子掩码继承：
- 父键掩码改写一档 => 世代+1，旧世代的子格摘要字节当场剪掉；
- 子键回填必须继承声明父键的现行世代，并落继承证（父键/子键/世代/证号）；
- 继承证砍半（缺列）=> 态回空，禁止假已继；
- 邻父子串、双钉混写、手填世代一律拒。
"""

from __future__ import annotations

import hashlib
import json
import time
import uuid
from pathlib import Path
from typing import Any

主键 = "06-mask-inherit"

错码_未继承 = "掩码未继承"
错码_邻串 = "邻父子串"
错码_双钉 = "双钉混写"
错码_无父 = "父键无掩"
错码_手填 = "掩码手填拒"
错码_同窗 = "父掩同窗闭"
错码_无答 = "权威无答"

落法_父行钉 = "父行钉"
落法_子旁贴 = "子旁贴"
落法集 = (落法_父行钉, 落法_子旁贴)

# 正例袋 / 半写袋目录隔离，各自只读自己那一袋
正例袋目录名 = "mask_inherit_ok"
半写袋目录名 = "mask_inherit_torn"

DDL = """
CREATE TABLE IF NOT EXISTS 掩码世代 (
  父键 TEXT PRIMARY KEY,
  世代 INTEGER NOT NULL,
  档位 TEXT NOT NULL,
  订时 REAL NOT NULL,
  内钉证号 TEXT NOT NULL DEFAULT '',
  窗标 INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS 父子挂 (
  子键 TEXT PRIMARY KEY,
  父键 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS 继承证 (
  证号 TEXT PRIMARY KEY,
  主键 TEXT NOT NULL DEFAULT '06-mask-inherit',
  父键 TEXT NOT NULL,
  子键 TEXT NOT NULL,
  世代 INTEGER,
  落法 TEXT NOT NULL DEFAULT '',
  新摘要 TEXT NOT NULL DEFAULT '',
  旧摘要 TEXT NOT NULL DEFAULT '',
  态 TEXT NOT NULL DEFAULT '活',
  时 REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS 掩码继承样 (
  样号 TEXT PRIMARY KEY,
  主键 TEXT NOT NULL,
  类型 TEXT NOT NULL,
  父键 TEXT NOT NULL,
  子键 TEXT NOT NULL,
  世代 INTEGER NOT NULL DEFAULT 0,
  档位 TEXT NOT NULL DEFAULT '',
  摘要 TEXT NOT NULL DEFAULT '',
  落法 TEXT NOT NULL DEFAULT '子旁贴',
  缺列 TEXT NOT NULL DEFAULT '',
  态 TEXT NOT NULL DEFAULT '待',
  说明 TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS 掩码设 (
  键 TEXT PRIMARY KEY,
  值 TEXT NOT NULL
);
"""


def _now() -> float:
    return time.time()


def _摘要(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def _开始(c) -> None:
    """把连接拉到显式写事务，避免隐式事务里再 BEGIN。"""
    if c.in_transaction:
        c.commit()
    c.execute("BEGIN IMMEDIATE")


def _回滚(c) -> None:
    if c.in_transaction:
        c.rollback()


def 初始化(c) -> None:
    c.executescript(DDL)
    c.execute(
        "INSERT OR IGNORE INTO 掩码设(键,值) VALUES('落法',?)", (落法_子旁贴,)
    )
    c.commit()


def _落法设置(c) -> str:
    row = c.execute("SELECT 值 FROM 掩码设 WHERE 键='落法'").fetchone()
    return row["值"] if row else 落法_子旁贴


def _取父(c, 父键: str):
    return c.execute("SELECT * FROM 掩码世代 WHERE 父键=?", (父键,)).fetchone()


def _取挂(c, 子键: str):
    return c.execute("SELECT * FROM 父子挂 WHERE 子键=?", (子键,)).fetchone()


def 是子键(c, 名键: str) -> bool:
    return _取挂(c, 名键) is not None


def 取父键(c, 子键: str) -> str:
    row = _取挂(c, 子键)
    return row["父键"] if row else ""


def _证全(证) -> bool:
    if not 证:
        return False
    return bool(
        证["证号"]
        and 证["父键"]
        and 证["子键"]
        and 证["世代"] is not None
        and 证["落法"] in 落法集
        and 证["新摘要"]
    )


def _取最新证(c, 父键: str, 子键: str):
    return c.execute(
        "SELECT * FROM 继承证 WHERE 父键=? AND 子键=? AND 态='活' "
        "ORDER BY 时 DESC, 证号 DESC LIMIT 1",
        (父键, 子键),
    ).fetchone()


def _取子格(c, 子键: str):
    return c.execute(
        "SELECT * FROM 正缓存格 WHERE 名键=? AND 态='活' "
        "ORDER BY 入时 DESC LIMIT 1",
        (子键,),
    ).fetchone()


def 取态(c, 父键: str | None = None, 子键: str | None = None) -> dict[str, Any]:
    """父子掩码当前态：父键、子键、继承证有无、掩码世代、掩继号、掩继态。"""
    父键 = 父键 or "svc.local"
    子键 = 子键 or "api.edge"
    父 = _取父(c, 父键)
    挂 = _取挂(c, 子键)
    证 = _取最新证(c, 父键, 子键)
    子格 = _取子格(c, 子键)
    配置落法 = _落法设置(c)
    证号 = 证["证号"] if 证 else ""
    有内钉 = bool(父 and 父["内钉证号"])

    有无 = "无"
    态 = "空"
    错 = ""
    if 挂 and 挂["父键"] != 父键:
        有无 = "有" if 证 else "无"
        态 = 错码_邻串
        错 = f"子键挂{挂['父键']}，不得串到{父键}"
    elif 父 is None:
        态 = 错码_无父
        错 = f"父键{父键}未钉世代"
    elif 配置落法 == 落法_父行钉 and 有内钉:
        # 父行钉：证钉在父键行内，子格不另贴
        有无 = "有"
        证号 = 父["内钉证号"]
        子格对上 = bool(子格 and 子格["掩码世代"] == 父["世代"])
        子贴坏 = bool(子格 and 子格["掩继号"])
        if 证 and not _证全(证):
            有无 = "半写"
            态 = "空"
            证号 = ""
            错 = "继承证缺列，禁假已继"
        elif 证 and 证["世代"] != 父["世代"]:
            态 = "旧掩"
            错 = f"证世代{证['世代']}落后于父{父['世代']}"
        elif 子贴坏:
            态 = 错码_双钉
            错 = "父行内钉又见子格旁贴"
        elif 子格对上:
            态 = "已继"
        else:
            态 = "空"
    elif 证 is None:
        有无 = "无"
        态 = "空"
    elif not _证全(证):
        有无 = "半写"
        态 = "空"
        证号 = ""
        错 = "继承证缺列，禁假已继"
    elif 有内钉 or (配置落法 == 落法_父行钉 and not 有内钉):
        有无 = "有"
        态 = 错码_双钉
        错 = "父行钉落法下证未钉父键行内（或子旁贴混写）"
    elif 证["落法"] != 配置落法:
        有无 = "有"
        态 = 错码_双钉
        错 = f"证落法{证['落法']}与设置{配置落法}混写"
    elif 证["世代"] != 父["世代"]:
        有无 = "有"
        态 = "旧掩"
        错 = f"证世代{证['世代']}落后于父{父['世代']}"
    else:
        有无 = "有"
        态 = "已继"

    子贴 = (子格["掩继号"] if 子格 else "") or ""
    内钉 = (父["内钉证号"] if 父 else "") or ""
    if 内钉 and 子贴 and 内钉 != 子贴 and 态 == "已继":
        态 = 错码_双钉
        错 = "父行内钉与子格旁贴两处证号不一致"

    return {
        "主键": 主键,
        "父键": 父键,
        "子键": 子键,
        "父档位": 父["档位"] if 父 else "",
        "掩码世代": 父["世代"] if 父 else 0,
        "落法": 配置落法,
        "继承证有无": 有无,
        "继承证数": c.execute(
            "SELECT COUNT(*) FROM 继承证 WHERE 父键=? AND 子键=? AND 态='活'",
            (父键, 子键),
        ).fetchone()[0],
        "掩继号": 证号 if 态 == "已继" else (证号 if 有无 in ("有", "半写") else ""),
        "掩继态": 态,
        "错": 错,
        "子格摘要": 子格["应答摘要"] if 子格 else "",
        "子格掩继号": 子贴,
    }


def _剪旧证(c, 父键: str, 现世代: int) -> int:
    rows = c.execute(
        "SELECT 证号,世代,落法,新摘要 FROM 继承证 "
        "WHERE 父键=? AND 态='活'",
        (父键,),
    ).fetchall()
    n = 0
    for r in rows:
        砍 = (
            r["世代"] is None
            or r["世代"] < 现世代
            or r["落法"] not in 落法集
            or not r["新摘要"]
        )
        if 砍:
            c.execute("UPDATE 继承证 SET 态='废' WHERE 证号=?", (r["证号"],))
            n += 1
    return n


def _剪旧子格(c, 父键: str, 子键: str | None, 现世代: int) -> int:
    q = "SELECT 格号,名键,掩码世代,态 FROM 正缓存格 WHERE 态='活'"
    args: tuple = ()
    if 子键:
        q += " AND 名键=?"
        args = (子键,)
    else:
        q += " AND 父键=?"
        args = (父键,)
    n = 0
    for r in c.execute(q, args).fetchall():
        if int(r["掩码世代"] or 0) < 现世代:
            c.execute(
                "UPDATE 正缓存格 SET 态='废', 应答摘要='', 掩继号='' WHERE 格号=?",
                (r["格号"],),
            )
            n += 1
    return n


def 父掩改写(c, 父键: str = "svc.local", 档位: str | None = None, 内钉: bool | None = None) -> dict:
    """父键掩码改一档：世代+1，剪旧证、剪旧子格字节；同键并发只留新世代。"""
    try:
        _开始(c)
        父 = _取父(c, 父键)
        if 父 is None:
            _回滚(c)
            return {"ok": False, "错码": 错码_无父, "父键": 父键}
        配置落法 = _落法设置(c)
        if 内钉 is True and 配置落法 != 落法_父行钉:
            _回滚(c)
            return {"ok": False, "错码": 错码_双钉, "父键": 父键}
        新世代 = int(父["世代"]) + 1
        新档位 = 档位 or 父["档位"]
        c.execute(
            "UPDATE 掩码世代 SET 世代=?, 档位=?, 订时=?, 内钉证号='', 窗标=窗标+1 "
            "WHERE 父键=?",
            (新世代, 新档位, _now(), 父键),
        )
        剪证 = _剪旧证(c, 父键, 新世代)
        剪格 = _剪旧子格(c, 父键, None, 新世代)
        c.commit()
    except Exception:
        _回滚(c)
        raise
    return {
        "ok": True,
        "父键": 父键,
        "世代": 新世代,
        "档位": 新档位,
        "已剪证": 剪证,
        "已剪格": 剪格,
    }


def 子键回填(
    c,
    父键: str = "svc.local",
    子键: str = "api.edge",
    落法: str | None = None,
    拟世代: int | None = None,
    新摘要: str | None = None,
    _钩=None,
) -> dict:
    """子键按声明父键现行世代回填，旁贴继承证；旧掩/邻串/混写一律红。

    拟世代 只给单测模拟“手上缓存了旧世代”的旧掩误回填，路由不得手填。
    """
    try:
        _开始(c)
        父 = _取父(c, 父键)
        if 父 is None:
            _回滚(c)
            return {"ok": False, "错码": 错码_无父, "父键": 父键}
        挂 = _取挂(c, 子键)
        if 挂 is None or 挂["父键"] != 父键:
            _回滚(c)
            return {
                "ok": False,
                "错码": 错码_邻串,
                "父键": 父键,
                "子键": 子键,
                "挂父键": 挂["父键"] if 挂 else "",
            }

        现世代 = int(父["世代"])
        窗标 = int(父["窗标"])
        配置落法 = _落法设置(c)

        if 拟世代 is not None and int(拟世代) != 现世代:
            # 旧掩误回填：先剪掉旧摘要字节，再红
            剪格 = _剪旧子格(c, 父键, 子键, 现世代)
            c.commit()
            return {
                "ok": False,
                "错码": 错码_未继承,
                "父键": 父键,
                "子键": 子键,
                "现行世代": 现世代,
                "拟世代": int(拟世代),
                "已剪旧格": 剪格,
            }

        if 落法 is not None and 落法 != 配置落法:
            _回滚(c)
            return {"ok": False, "错码": 错码_双钉, "落法": 落法, "设置": 配置落法}

        if 父["内钉证号"] and 配置落法 == 落法_子旁贴:
            _回滚(c)
            return {
                "ok": False,
                "错码": 错码_双钉,
                "父键": 父键,
                "内钉证号": 父["内钉证号"],
            }

        if _钩 is not None:
            _钩(c)

        再看 = _取父(c, 父键)
        if 再看 is None or int(再看["世代"]) != 现世代 or int(再看["窗标"]) != 窗标:
            _回滚(c)
            return {
                "ok": False,
                "错码": 错码_同窗,
                "父键": 父键,
                "子键": 子键,
                "现世代": 现世代,
                "再看世代": int(再看["世代"]) if 再看 else 0,
            }

        摘要 = 新摘要
        if 摘要 is None:
            权 = c.execute("SELECT * FROM 权威答 WHERE 名键=?", (子键,)).fetchone()
            if 权 is None:
                _回滚(c)
                return {"ok": False, "错码": 错码_无答, "子键": 子键}
            摘要 = 权["应答摘要"]

        证号 = f"掩继-{子键}-{现世代}-{int(_now() * 1000)}-{uuid.uuid4().hex[:4]}"
        c.execute(
            "INSERT INTO 继承证(证号,主键,父键,子键,世代,落法,新摘要,旧摘要,态,时) "
            "VALUES(?,?,?,?,?,?,?,?,?,?)",
            (证号, 主键, 父键, 子键, 现世代, 配置落法, 摘要, "", "活", _now()),
        )

        剪格 = _剪旧子格(c, 父键, 子键, 现世代)
        新格号 = f"正-掩继-{子键}-{int(_now() * 1000)}"
        if 配置落法 == 落法_父行钉:
            c.execute(
                "UPDATE 掩码世代 SET 内钉证号=? WHERE 父键=?", (证号, 父键)
            )
            子贴 = ""
        else:
            子贴 = 证号
        c.execute(
            "INSERT INTO 正缓存格(格号,名键,应答摘要,TTL秒,入时,态,掩继号,掩码世代,父键) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (新格号, 子键, 摘要, 120, _now(), "活", 子贴, 现世代, 父键),
        )
        c.execute(
            "INSERT INTO 命中账(账号,问号,名键,命中态,时,掩继号) VALUES(?,?,?,?,?,?)",
            (
                f"账-掩继-{int(_now() * 1000)}",
                f"掩继-{子键}",
                子键,
                "掩继回填",
                _now(),
                证号,
            ),
        )
        c.commit()
    except Exception:
        _回滚(c)
        raise
    return {
        "ok": True,
        "父键": 父键,
        "子键": 子键,
        "世代": 现世代,
        "落法": 配置落法,
        "证号": 证号,
        "掩继号": 证号,
        "摘要": 摘要,
        "格号": 新格号,
        "已剪旧格": 剪格,
    }


def 半写继承证(c, 父键: str = "svc.local", 子键: str = "api.edge", 缺列: str = "世代") -> dict:
    """造一张砍半继承证（缺列），用于回空演示。"""
    _开始(c)
    父 = _取父(c, 父键)
    if 父 is None:
        _回滚(c)
        return {"ok": False, "错码": 错码_无父, "父键": 父键}
    证号 = f"掩继-半-{int(_now() * 1000)}-{uuid.uuid4().hex[:4]}"
    值: dict[str, Any] = {
        "证号": 证号,
        "父键": 父键,
        "子键": 子键,
        "世代": 父["世代"],
        "落法": _落法设置(c),
        "新摘要": "",
    }
    值[缺列] = None if 缺列 == "世代" else ""
    c.execute(
        "INSERT INTO 继承证(证号,主键,父键,子键,世代,落法,新摘要,旧摘要,态,时) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (
            证号,
            主键,
            值.get("父键") or "",
            值.get("子键") or "",
            值.get("世代"),
            值.get("落法") or "",
            值.get("新摘要") or "",
            "",
            "活",
            _now(),
        ),
    )
    c.commit()
    return {"ok": True, "证号": 证号, "缺列": 缺列, "态": "半写"}


def 清残(c) -> dict:
    """清半写袋残留：砍半证/旧世代证一律废，拉起后禁假已继。"""
    _开始(c)
    n = 0
    for r in c.execute("SELECT * FROM 继承证 WHERE 态='活'").fetchall():
        父 = _取父(c, r["父键"])
        砍 = (
            not _证全(r)
            or 父 is None
            or r["世代"] != 父["世代"]
        )
        if 砍:
            c.execute("UPDATE 继承证 SET 态='废' WHERE 证号=?", (r["证号"],))
            n += 1
    c.commit()
    return {"ok": True, "已清残": n}


def 样张回翻(c, 样号: str) -> dict:
    """邻父子串等样张可回翻：按样本类型重演一次，不改落库。"""
    样 = c.execute("SELECT * FROM 掩码继承样 WHERE 样号=?", (样号,)).fetchone()
    if 样 is None:
        return {"ok": False, "错码": "样号无", "样号": 样号}
    类 = 样["类型"]
    if 类 == "邻串":
        r = 子键回填(c, 样["父键"], 样["子键"])
        return {
            "ok": False,
            "错码": r.get("错码", 错码_邻串),
            "样号": 样号,
            "父键": 样["父键"],
            "子键": 样["子键"],
            "可回翻": True,
        }
    if 类 == "半写":
        r = 半写继承证(c, 样["父键"], 样["子键"], 样["缺列"] or "世代")
        return {"ok": True, "样号": 样号, "类型": 类, "证号": r["证号"], "可回翻": True}
    # 正例
    剪证 = _剪旧证(c, 样["父键"], 10**9)
    c.commit()
    r = 子键回填(c, 样["父键"], 样["子键"])
    return {"ok": r.get("ok", False), "样号": 样号, "类型": 类, "行": r, "可回翻": True}


def 校继承(c, 子键: str) -> dict:
    """权威刷新回填入口吃这一口：子键必须有现行世代的有效继承证。

    无证/证已剪（态空）时可走现行世代重继（入口当场补证），不得吃旧掩；
    邻串/双钉/旧掩/半写一律红。
    """
    父键 = 取父键(c, 子键)
    if not 父键:
        return {"ok": True, "是子键": False, "证号": "", "世代": 0, "父键": ""}
    态 = 取态(c, 父键, 子键)
    if 态["掩继态"] == "已继":
        return {
            "ok": True,
            "是子键": True,
            "待继承": False,
            "父键": 父键,
            "子键": 子键,
            "证号": 态["掩继号"],
            "世代": 态["掩码世代"],
            "落法": 态["落法"],
        }
    if 态["掩继态"] == "空" and 态["继承证有无"] == "无":
        return {
            "ok": True,
            "是子键": True,
            "待继承": True,
            "父键": 父键,
            "子键": 子键,
            "证号": "",
            "世代": 态["掩码世代"],
            "落法": 态["落法"],
            "说明": "无现行证，入口按父键现行世代重继",
        }
    return {
        "ok": False,
        "是子键": True,
        "错码": 错码_未继承,
        "父键": 父键,
        "子键": 子键,
        "掩继态": 态["掩继态"],
        "掩码世代": 态["掩码世代"],
    }


def 核掩继承(c) -> dict:
    """析核对移交：父键、子键、继承证有无、掩码世代。"""
    态 = 取态(c, "svc.local", "api.edge")
    邻 = 取态(c, "mail.relay", "smtp.relay")
    红 = []
    for t in (态, 邻):
        if t["掩继态"] in (错码_邻串, 错码_双钉, "旧掩"):
            红.append({"子键": t["子键"], "掩继态": t["掩继态"]})
    半写 = c.execute(
        "SELECT COUNT(*) FROM 继承证 WHERE 态='活' AND (世代 IS NULL OR 落法='' OR 新摘要='')"
    ).fetchone()[0]
    return {
        "父键": 态["父键"],
        "子键": 态["子键"],
        "继承证有无": 态["继承证有无"],
        "掩继号": 态["掩继号"],
        "掩码世代": 态["掩码世代"],
        "掩继态": 态["掩继态"],
        "邻对": {"父键": 邻["父键"], "子键": 邻["子键"], "掩继态": 邻["掩继态"]},
        "半写证": 半写,
        "红": 红,
    }


def 种子(c, 预置目录: str | Path | None = None) -> dict:
    """父键已改掩一档，子键待回填；样张按 06-mask-inherit 主键装袋。"""
    if 预置目录 is None:
        from app.db import 预置目录 as 默认预置目录

        预置目录 = 默认预置目录
    初始化(c)
    c.execute("DELETE FROM 父子挂")
    c.execute("DELETE FROM 掩码世代")
    c.execute("DELETE FROM 继承证")
    c.execute("DELETE FROM 掩码继承样")
    for 子, 父 in (("api.edge", "svc.local"), ("smtp.relay", "mail.relay")):
        c.execute("INSERT INTO 父子挂(子键,父键) VALUES(?,?)", (子, 父))
    now = _now()
    c.execute(
        "INSERT INTO 掩码世代(父键,世代,档位,订时,内钉证号,窗标) VALUES(?,?,?,?,?,?)",
        ("svc.local", 2, "掩-Ⅱ", now, "", 0),
    )
    c.execute(
        "INSERT INTO 掩码世代(父键,世代,档位,订时,内钉证号,窗标) VALUES(?,?,?,?,?,?)",
        ("mail.relay", 1, "掩-Ⅰ", now, "", 0),
    )
    样数 = 0
    if 预置目录:
        for 袋 in (正例袋目录名, 半写袋目录名):
            路径 = Path(预置目录) / 袋 / f"{袋}.json"
            if not 路径.exists():
                continue
            try:
                包 = json.loads(路径.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if 包.get("主键") != 主键:
                continue
            for s in 包.get("样本", []):
                样号 = s.get("样号") or f"掩样-{袋}-{样数}"
                c.execute(
                    "INSERT OR REPLACE INTO 掩码继承样"
                    "(样号,主键,类型,父键,子键,世代,档位,摘要,落法,缺列,态,说明) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        样号,
                        主键,
                        s.get("类型", "正例"),
                        s.get("父键", ""),
                        s.get("子键", ""),
                        int(s.get("世代", 0)),
                        s.get("档位", ""),
                        s.get("摘要", ""),
                        s.get("落法", 落法_子旁贴),
                        s.get("缺列", ""),
                        s.get("态", "待"),
                        s.get("说明", ""),
                    ),
                )
                样数 += 1
    c.commit()
    return {"ok": True, "样数": 样数, "父键": "svc.local", "子键": "api.edge", "世代": 2}
