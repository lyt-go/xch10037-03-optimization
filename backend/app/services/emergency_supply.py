"""应急物资领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EmergencySupplyService(BaseModuleService):
    MODULE = "emergency_supply"
    ENTITY = "物资档案"
    OPERATION_TERM = "确认充足"
    ACTION_HOLD = None
    LIST_FIELDS = ["物资编号", "物资名称", "规格型号", "数量", "存放位置", "有效期", "管理员", "备注说明"]
    REQUIRED_FIELDS = ["物资编号", "物资名称", "规格型号"]
    STATUS_ORDER = ["充足", "需补充", "已过期", "已更新"]
    ACTION_RULES = {"确认充足": "充足", "申请补充": "需补充", "标记过期": "已过期"}
    NEGATIVE_ACTIONS = []
