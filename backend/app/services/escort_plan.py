"""押运计划领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EscortPlanService(BaseModuleService):
    MODULE = "escort_plan"
    ENTITY = "押运记录"
    OPERATION_TERM = "开始押运"
    ACTION_HOLD = None
    LIST_FIELDS = ["押运编号", "转移编号", "押运人员", "押运时段", "通讯方式", "异常记录", "记录人", "记录时间"]
    REQUIRED_FIELDS = ["押运编号", "转移编号", "押运人员"]
    STATUS_ORDER = ["已安排", "押运中", "已抵达", "异常上报"]
    ACTION_RULES = {"开始押运": "押运中", "抵达确认": "已抵达", "上报异常": "异常上报"}
    NEGATIVE_ACTIONS = []
