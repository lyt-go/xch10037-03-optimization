"""跨模块关联查询路由：提供放射源安全监管系统各模块间的数据贯通API。
注意：所有固定路径必须在 /entity/ 和 /source-flow/ 动态路径之前注册。
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.services.cross_module import cross_module_service

router = APIRouter(prefix="/api/cross", tags=["跨模块关联"])


# ═══════════════════════════════════════════════════════════════════
# 固定路径: 必须在动态路径 /entity/{module}/{entry_id} 之前注册
# ═══════════════════════════════════════════════════════════════════

@router.get("/transfer-with-source")
def transfer_with_source():
    """链路1: 转移申请 ↔ 放射源档案"""
    return cross_module_service.transfer_apply_with_source()


@router.get("/dose-with-source")
def dose_with_source():
    """链路2: 剂量监测 ↔ 放射源"""
    return cross_module_service.dose_monitor_with_source()


@router.get("/shield-calibration")
def shield_calibration():
    """链路3: 屏蔽检查 → 设备校准"""
    return cross_module_service.shield_inspect_trigger_calibration()


@router.get("/route-with-transfer")
def route_with_transfer():
    """链路4: 运输路线 ↔ 转移申请"""
    return cross_module_service.route_with_transfer()


@router.get("/waste-with-retirement")
def waste_with_retirement():
    """链路5: 废源处理 ↔ 源项退役方案"""
    return cross_module_service.waste_with_retirement()


@router.get("/event-with-source")
def event_with_source():
    """链路6: 异常事件 ↔ 放射源"""
    return cross_module_service.event_with_source()


@router.get("/audit-with-license")
def audit_with_license():
    """链路7: 年度审查 ↔ 许可证核验"""
    return cross_module_service.audit_with_license()


@router.get("/package-escort")
def package_escort():
    """链路8: 运输包装 → 押运计划"""
    return cross_module_service.package_affect_escort()


@router.get("/personnel-source")
def personnel_source():
    """链路9: 人员剂量 → 放射源使用单位"""
    return cross_module_service.personnel_dose_with_source_unit()


@router.get("/boundary-dose")
def boundary_dose():
    """链路10: 边界监测 ↔ 剂量监测"""
    return cross_module_service.boundary_with_dose()


@router.get("/event-drill")
def event_drill():
    """链路11: 异常事件 → 应急演练"""
    return cross_module_service.event_with_drill()


@router.get("/dose-personnel")
def dose_personnel():
    """链路12: 剂量监测 → 人员剂量"""
    return cross_module_service.dose_with_personnel()


@router.get("/training-drill")
def training_drill():
    """链路13: 培训课程 → 应急演练"""
    return cross_module_service.training_with_drill()


@router.get("/supply-drill")
def supply_drill():
    """链路14: 应急物资 → 应急演练"""
    return cross_module_service.supply_with_drill()


@router.get("/boundary-source-shield")
def boundary_source_shield():
    """链路15: 边界监测 → 放射源+屏蔽检查"""
    return cross_module_service.boundary_with_source_and_shield()


@router.get("/escort-route-package")
def escort_route_package():
    """链路16: 押运计划 → 运输路线+运输包装"""
    return cross_module_service.escort_with_route_and_package()


@router.get("/report-stats")
def report_stats():
    """链路17: 监管报告 → 多模块统计"""
    return cross_module_service.report_module_stats()


@router.get("/retire-waste-transfer")
def retire_waste_transfer():
    """链路18: 源项退役 → 废源处理+转移申请"""
    return cross_module_service.retirement_with_waste_and_transfer()


@router.get("/full-report")
def full_report():
    """生成完整的跨模块关联报告"""
    return cross_module_service.full_cross_report()


# ═══════════════════════════════════════════════════════════════════
# 动态路径: 必须放在所有固定路径之后，否则会错误匹配固定段
# ═══════════════════════════════════════════════════════════════════

@router.get("/entity/{module}/{entry_id}")
def entity_cross_links(module: str, entry_id: int):
    """查询指定实体在所有模块中的关联数据"""
    result = cross_module_service.entity_cross_links(module, entry_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/source-flow/{source_id}")
def source_flow(source_id: int):
    """查询指定放射源的完整流转链路"""
    result = cross_module_service.source_with_transfers(source_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result