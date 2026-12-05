from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator

from app.db import 连接
from app.modules import 析钉栈, 掩码继承

api = APIRouter()


class 窗体(BaseModel):
    条数: int = Field(default=3, ge=1, le=8)
    名键: str = "svc.local"
    现在: float | None = None


class 父掩窗体(BaseModel):
    父键: str = "svc.local"
    档位: str | None = None


class 子回窗体(BaseModel):
    父键: str = "svc.local"
    子键: str = "api.edge"

    model_config = {"extra": "forbid"}

    @model_validator(mode="before")
    @classmethod
    def _禁手填世代(cls, 值):
        if isinstance(值, dict):
            禁区 = {"世代", "掩码世代", "世代号", "掩继号"}
            越 = 禁区 & set(值)
            if 越:
                raise ValueError(f"掩码世代禁运营手填:{','.join(sorted(越))}")
        return 值


class 半写窗体(BaseModel):
    父键: str = "svc.local"
    子键: str = "api.edge"
    缺列: str = "世代"


class 校窗体(BaseModel):
    子键: str = "api.edge"


class 落法窗体(BaseModel):
    落法: str = "子旁贴"


class 样窗体(BaseModel):
    样号: str = ""


def _run(fn, *a, **kw):
    c = 连接()
    try:
        return fn(c, *a, **kw)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    finally:
        c.close()


@api.get("/api/健康")
def 健康():
    return {"ok": True, "名": "析钉"}


@api.get("/api/情概况")
def 情概况():
    return _run(析钉栈.情概况)


@api.get("/api/列表/{name}")
def 列表(name: str):
    return _run(析钉栈.列表, name)


@api.post("/api/清场归零")
def 清场归零():
    return _run(析钉栈.清场归零)


@api.post("/api/灌一撮问询")
def 灌一撮问询(body: 窗体):
    return _run(析钉栈.灌一撮问询, body.条数)


@api.post("/api/扫废到期")
def 扫废到期(body: 窗体):
    return _run(析钉栈.扫废到期, body.现在)


@api.post("/api/权威刷新回填")
def 权威刷新回填(body: 窗体):
    return _run(析钉栈.权威刷新回填, body.名键)


@api.post("/api/半截回填")
def 半截回填(body: 窗体):
    return _run(析钉栈.半截回填, body.名键)


@api.get("/api/析核对")
def 析核对():
    return _run(析钉栈.析核对)


# ---- 掩码继承（06-mask-inherit）：父掩改写 / 子键回填 分路由 ----


@api.post("/api/掩码继承/父掩改写")
def 掩码继承_父掩改写(body: 父掩窗体):
    return _run(掩码继承.父掩改写, body.父键, body.档位)


@api.post("/api/掩码继承/子键回填")
def 掩码继承_子键回填(body: 子回窗体):
    # 路由不接受手填世代：世代只从父键行内取
    return _run(掩码继承.子键回填, body.父键, body.子键)


@api.post("/api/掩码继承/权威回填入口")
def 掩码继承_权威回填入口(body: 子回窗体):
    return _run(析钉栈.权威刷新回填, body.子键)


@api.post("/api/掩码继承/半写证")
def 掩码继承_半写证(body: 半写窗体):
    return _run(掩码继承.半写继承证, body.父键, body.子键, body.缺列)


@api.post("/api/掩码继承/清残")
def 掩码继承_清残():
    return _run(掩码继承.清残)


@api.get("/api/掩码继承/态")
def 掩码继承_态(父键: str = "svc.local", 子键: str = "api.edge"):
    return _run(掩码继承.取态, 父键, 子键)


@api.get("/api/掩码继承/校验")
def 掩码继承_校验(子键: str = "api.edge"):
    return _run(掩码继承.校继承, 子键)


@api.get("/api/掩码继承/样张")
def 掩码继承_样张():
    return _run(析钉栈.列表, "掩码继承样")


@api.post("/api/掩码继承/样张回翻")
def 掩码继承_样张回翻(body: 样窗体):
    return _run(掩码继承.样张回翻, body.样号)


@api.get("/api/掩码继承/落法")
def 掩码继承_落法():
    def _读(c):
        return {
            "落法": 掩码继承._落法设置(c),
            "可选": list(掩码继承.落法集),
            "说明": "父行钉：证钉父键行内；子旁贴：证贴子格旁。双钉混写拒。",
        }
    return _run(_读)


@api.post("/api/掩码继承/落法")
def 掩码继承_设落法(body: 落法窗体):
    def _写(c, 值: str):
        if 值 not in 掩码继承.落法集:
            raise ValueError(f"落法未知:{值}")
        c.execute("UPDATE 掩码设 SET 值=? WHERE 键='落法'", (值,))
        c.commit()
        return {"ok": True, "落法": 值}
    return _run(_写, body.落法)
