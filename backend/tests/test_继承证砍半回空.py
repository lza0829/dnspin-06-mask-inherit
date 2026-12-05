"""继承证砍半回空：缺列的继承证态回空，拉起清残后禁假已继。"""
from app.db import 连接, 库路径
from app.modules import 掩码继承, 析钉栈


def setup_function():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def test_继承证砍半回空():
    c = 连接()
    掩码继承.子键回填(c, "svc.local", "api.edge")
    半 = 掩码继承.半写继承证(c, "svc.local", "api.edge", 缺列="世代")
    assert 半["ok"] and 半["证号"]

    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    # 最新证是砍半证 => 态回空，不得已继
    assert 态["掩继态"] == "空"
    assert 态["继承证有无"] == "半写"
    assert 态["掩继号"] == ""
    c.close()


def test_清残拉起后禁假已继():
    c = 连接()
    掩码继承.子键回填(c, "svc.local", "api.edge")
    掩码继承.半写继承证(c, "svc.local", "api.edge", 缺列="新摘要")
    r = 掩码继承.清残(c)
    assert r["ok"] and r["已清残"] >= 1
    # 残证已废；只余正证，态应回到已继
    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    assert 态["继承证有无"] in ("有", "无")
    残 = c.execute(
        "SELECT COUNT(*) FROM 继承证 WHERE 态='活' AND (世代 IS NULL OR 新摘要='')"
    ).fetchone()[0]
    assert 残 == 0
    c.close()
