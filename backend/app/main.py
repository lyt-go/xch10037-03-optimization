"""放射源安全监管与流转追踪系统 后端服务入口。

启动：uvicorn app.main:app --host 127.0.0.1 --port 8000
健康检查：GET /api/health
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import ROUTERS
from app.store import store

app = FastAPI(title="放射源安全监管与流转追踪系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health() -> dict[str, object]:
    """健康检查：确认服务已经监听、示例数据已经就绪。"""
    return {"ok": True, "app": settings.app_name, "modules": len(store.module_names())}


@app.get("/api/overview")
def overview() -> dict[str, object]:
    """运营概览：把各业务模块的待处理量汇总成看板卡片，包含跨模块异常关联。"""
    overview_data = store.overview()
    # 追加跨模块关联异常统计
    cross_summary = {
        "shield_deficient": len([s for s in store.rows("shield_inspect") if s.get("status") == "屏蔽不足"]),
        "package_failed": len([p for p in store.rows("transport_package") if p.get("status") == "不合格"]),
        "dose_high": len([d for d in store.rows("dose_monitor") if d.get("status") == "剂量偏高"]),
        "personnel_exceeded": len([p for p in store.rows("personnel_dose") if p.get("status") == "剂量超限"]),
        "boundary_high": len([b for b in store.rows("boundary_monitor") if b.get("status") == "边界偏高"]),
        "license_expiring": len([l for l in store.rows("license_check") if l.get("status") == "即将到期"]),
    }
    overview_data["cross_summary"] = cross_summary
    return overview_data


# 资源路由含 /api/{module}，必须放在 health / overview / cross 之后注册，
# 否则固定路径会被动态路径抢先匹配。
for module in ROUTERS:
    app.include_router(module.router)
