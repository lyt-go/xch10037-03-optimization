"""边界监测领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class BoundaryMonitorService(BaseModuleService):
    MODULE = "boundary_monitor"
    ENTITY = "边界记录"
    OPERATION_TERM = "确认合规"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "监测区域", "边界剂量", "环境本底", "比对差值", "监测方法", "监测人", "监测日期"]
    REQUIRED_FIELDS = ["记录编号", "监测区域", "边界剂量"]
    STATUS_ORDER = ["已监测", "边界合规", "边界偏高", "已处置"]
    ACTION_RULES = {"确认合规": "边界合规", "标记偏高": "边界偏高", "处置完成": "已处置"}
    NEGATIVE_ACTIONS = []
