"""邻父子串禁：子键只能吃自己声明父键的世代，不得借邻父键；双钉混写拒。"""
from app.db import 连接, 库路径
from app.modules import 掩码继承, 析钉栈


def setup_function():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def test_邻父子串禁():
    c = 连接()
    # api.edge 挂 svc.local，拿 mail.relay 作父键回填 => 邻串红
    r = 掩码继承.子键回填(c, "mail.relay", "api.edge")
    assert not r["ok"]
    assert r["错码"] == "邻父子串"
    态 = 掩码继承.取态(c, "mail.relay", "api.edge")
    assert 态["掩继态"] == "邻父子串"
    c.close()


def test_双钉混写当场红():
    c = 连接()
    # 默认子旁贴，先正回填
    掩码继承.子键回填(c, "svc.local", "api.edge")
    # 有人在父行内钉一笔 => 双钉混写
    c.execute(
        "UPDATE 掩码世代 SET 内钉证号='钉-私设' WHERE 父键='svc.local'"
    )
    c.commit()
    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    assert 态["掩继态"] == "双钉混写"
    c.close()


def test_样张可回翻邻串():
    c = 连接()
    样 = c.execute(
        "SELECT 样号 FROM 掩码继承样 WHERE 类型='邻串' LIMIT 1"
    ).fetchone()
    assert 样 is not None
    r = 掩码继承.样张回翻(c, 样["样号"])
    assert r["可回翻"] is True
    assert r["错码"] == "邻父子串"
    c.close()
