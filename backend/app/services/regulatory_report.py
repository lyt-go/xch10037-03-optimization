"""监管报告领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RegulatoryReportService(BaseModuleService):
    MODULE = "regulatory_report"
    ENTITY = "报告档案"
    OPERATION_TERM = "提交审核"
    ACTION_HOLD = None
    LIST_FIELDS = ["报告编号", "报告周期", "源项总数", "异常事件数", "整改情况", "下一步计划", "编制人", "编制日期"]
    REQUIRED_FIELDS = ["报告编号", "报告周期", "源项总数"]
    STATUS_ORDER = ["编制中", "已提交", "已审核", "已发布"]
    ACTION_RULES = {"提交审核": "已提交", "审核通过": "已审核", "发布报告": "已发布"}
    NEGATIVE_ACTIONS = []
