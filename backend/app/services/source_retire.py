"""源项退役领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class SourceRetireService(BaseModuleService):
    MODULE = "source_retire"
    ENTITY = "退役方案"
    OPERATION_TERM = "提交审批"
    ACTION_HOLD = None
    LIST_FIELDS = ["方案编号", "放射源编号", "退役方式", "处置单位", "经费预算", "实施方案", "编制人", "编制日期"]
    REQUIRED_FIELDS = ["方案编号", "放射源编号", "退役方式"]
    STATUS_ORDER = ["编制中", "待审批", "执行中", "已完成"]
    ACTION_RULES = {"提交审批": "待审批", "开始执行": "执行中", "完成退役": "已完成"}
    NEGATIVE_ACTIONS = []
