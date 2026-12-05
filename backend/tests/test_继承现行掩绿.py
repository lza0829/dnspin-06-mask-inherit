"""继承现行掩绿：父键改掩后，子键按现行世代回填，掩继态已继、证全。"""
from app.db import 连接, 库路径
from app.modules import 掩码继承, 析钉栈


def setup_function():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def test_继承现行掩绿():
    c = 连接()
    父 = 掩码继承.父掩改写(c, "svc.local", "掩-Ⅱ")
    assert 父["ok"] and 父["世代"] == 3
    r = 掩码继承.子键回填(c, "svc.local", "api.edge")
    assert r["ok"], r
    assert r["世代"] == 3
    assert r["掩继号"] and r["证号"] == r["掩继号"]

    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    assert 态["掩继态"] == "已继"
    assert 态["继承证有无"] == "有"
    assert 态["掩码世代"] == 3
    assert 态["掩继号"]

    # 继承证必须翻到父键、子键、掩码世代、证号
    证 = c.execute(
        "SELECT * FROM 继承证 WHERE 父键='svc.local' AND 子键='api.edge' AND 态='活'"
    ).fetchone()
    assert 证 is not None
    assert 证["世代"] == 3
    assert 证["证号"] == 态["掩继号"]

    # 子格现行世代吃新掩，摘要字节来自权威
    子格 = c.execute(
        "SELECT * FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchone()
    assert 子格["掩码世代"] == 3
    assert 子格["应答摘要"] == r["摘要"]
    c.close()


def test_父掩改写剪旧子格字节():
    c = 连接()
    掩码继承.子键回填(c, "svc.local", "api.edge")
    父 = 掩码继承.父掩改写(c, "svc.local", "掩-Ⅲ")
    assert 父["ok"]
    # 旧世代子格被剪：不得留有活格旧摘要
    活 = c.execute(
        "SELECT * FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchall()
    assert len(活) == 0, 活
    废 = c.execute(
        "SELECT 应答摘要 FROM 正缓存格 WHERE 名键='api.edge' AND 态='废'"
    ).fetchall()
    assert all(r["应答摘要"] == "" for r in 废)
    c.close()


def test_掩继号禁运营手填():
    """子键回填路由的窗体不得带世代字段：手填世代被 400 整拒。"""
    import os
    import tempfile

    os.environ["数据目录"] = tempfile.mkdtemp()
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as cl:
        r = cl.post(
            "/api/掩码继承/子键回填",
            json={"父键": "svc.local", "子键": "api.edge", "世代": 99},
        )
        assert r.status_code == 422, r.text
        # 不手填：世代只能来自父键行内
        ok = cl.post("/api/掩码继承/子键回填", json={"父键": "svc.local", "子键": "api.edge"})
        assert ok.status_code == 200, ok.text
        assert ok.json()["世代"] == 2


