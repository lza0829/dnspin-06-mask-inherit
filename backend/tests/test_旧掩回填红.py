"""旧掩回填红：手上缓存旧世代回填必须红，旧摘要字节不得残留子格。"""
from app.db import 连接, 库路径
from app.modules import 掩码继承, 析钉栈


def setup_function():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()


def test_旧掩回填红():
    c = 连接()
    父 = 掩码继承.父掩改写(c, "svc.local", "掩-Ⅱ")
    assert 父["ok"] and 父["世代"] == 3
    # 模拟：手上缓存仍是父键改掩前的旧世代 2
    r = 掩码继承.子键回填(c, "svc.local", "api.edge", 拟世代=2)
    assert not r["ok"]
    assert r["错码"] == "掩码未继承"
    # 旧摘要字节不得残留子格
    assert r["已剪旧格"] >= 0
    活 = c.execute(
        "SELECT * FROM 正缓存格 WHERE 名键='api.edge' AND 态='活'"
    ).fetchall()
    assert all(int(g["掩码世代"] or 0) >= 3 for g in 活)
    # 不得落成“已继”证
    assert c.execute(
        "SELECT COUNT(*) FROM 继承证 WHERE 子键='api.edge' AND 世代<3 AND 态='活'"
    ).fetchone()[0] == 0
    c.close()


def test_无证旧掩回填绿即错():
    c = 连接()
    # 父键世代 2，子键此前无证也未回填；有人拿旧摘要直接塞活格并标世代 1
    c.execute(
        "INSERT INTO 正缓存格(格号,名键,应答摘要,TTL秒,入时,态,掩码世代,父键) "
        "VALUES(?,?,?,?,?,?,?,?)",
        ("正-旧-私塞", "api.edge", "deadbeefdeadbeef", 120, 1.0, "活", 1, "svc.local"),
    )
    c.commit()
    态 = 掩码继承.取态(c, "svc.local", "api.edge")
    # 无证、旧掩 => 不得判已继
    assert 态["掩继态"] != "已继"
    assert 态["继承证有无"] == "无"
    c.close()
