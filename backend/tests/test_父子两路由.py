"""父子两路由：父行钉落法、子旁贴落法各走一遍；双钉混写当场红。"""
import os
import tempfile

from app.db import 连接, 库路径
from app.modules import 掩码继承, 析钉栈


def setup_function():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def test_父行钉世代钉父键行内():
    c = 连接()
    c.execute("UPDATE 掩码设 SET 值='父行钉' WHERE 键='落法'")
    c.commit()
    r = 掩码继承.子键回填(c, "svc.local", "api.edge")
    assert r["ok"]
    父 = c.execute("SELECT * FROM 掩码世代 WHERE 父键='svc.local'").fetchone()
    assert 父["内钉证号"] == r["证号"], "父行钉：证号须钉父键行内"
    子格 = c.execute(
        "SELECT * FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchone()
    assert 子格["掩继号"] == "", "父行钉：子格不得另贴"
    assert 子格["掩码世代"] == 2
    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    assert 态["掩继态"] == "已继"
    assert 态["掩继号"] == 父["内钉证号"]
    c.close()


def test_落法切换后旧钉成双钉红():
    c = 连接()
    c.execute("UPDATE 掩码设 SET 值='父行钉' WHERE 键='落法'")
    c.commit()
    掩码继承.子键回填(c, "svc.local", "api.edge")
    # 改回子旁贴：父行内钉未除 => 双钉混写
    c.execute("UPDATE 掩码设 SET 值='子旁贴' WHERE 键='落法'")
    c.commit()
    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    assert 态["掩继态"] == "双钉混写", 态
    c.close()


def test_子旁贴证贴子格旁():
    c = 连接()
    r = 掩码继承.子键回填(c, "svc.local", "api.edge")
    assert r["ok"]
    子格 = c.execute(
        "SELECT * FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchone()
    assert 子格["掩继号"] == r["证号"], "子旁贴：证号须贴子格旁"
    父 = c.execute("SELECT * FROM 掩码世代 WHERE 父键='svc.local'").fetchone()
    assert 父["内钉证号"] == "", "子旁贴：父行不钉"
    c.close()


def test_父母子两路由各走一遍():
    os.environ["数据目录"] = tempfile.mkdtemp()
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as cl:
        # 父掩改写路由
        p = cl.post("/api/掩码继承/父掩改写", json={"父键": "svc.local", "档位": "掩-Ⅲ"})
        assert p.status_code == 200 and p.json()["ok"], p.text
        assert p.json()["世代"] == 3
        # 子键回填路由
        s = cl.post("/api/掩码继承/子键回填", json={"父键": "svc.local", "子键": "api.edge"})
        assert s.status_code == 200 and s.json()["ok"], s.text
        assert s.json()["世代"] == 3
        assert cl.get("/api/掩码继承/态").json()["掩继态"] == "已继"


def test_父掩同窗失败闭():
    """子回填读到世代后、提交前父键窗标变了 => 同窗失败闭，整单回滚不留证。"""
    c = 连接()

    def _同窗改父(连):
        # 模拟另一路在子回填窗口内改了父掩
        连.execute(
            "UPDATE 掩码世代 SET 窗标=窗标+1 WHERE 父键='svc.local'"
        )

    前证 = c.execute("SELECT COUNT(*) FROM 继承证").fetchone()[0]
    r = 掩码继承.子键回填(c, "svc.local", "api.edge", _钩=_同窗改父)
    assert not r["ok"]
    assert r["错码"] == "父掩同窗闭", r
    后证 = c.execute("SELECT COUNT(*) FROM 继承证").fetchone()[0]
    assert 后证 == 前证, "同窗失败闭：不得留半张继承证"
    活格 = c.execute(
        "SELECT COUNT(*) FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchone()[0]
    assert 活格 == 0
    c.close()
