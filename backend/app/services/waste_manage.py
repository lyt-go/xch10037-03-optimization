"""废源处理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class WasteManageService(BaseModuleService):
    MODULE = "waste_manage"
    ENTITY = "废源记录"
    OPERATION_TERM = "开始处理"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "放射源编号", "退役原因", "处理方式", "接收单位", "处理日期", "经办人", "备注说明"]
    REQUIRED_FIELDS = ["记录编号", "放射源编号", "退役原因"]
    STATUS_ORDER = ["待处理", "处理中", "已送贮", "已归档"]
    ACTION_RULES = {"开始处理": "处理中", "确认送贮": "已送贮", "归档记录": "已归档"}
    NEGATIVE_ACTIONS = []
