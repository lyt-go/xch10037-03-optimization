"""培训课程领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class TrainingProgramService(BaseModuleService):
    MODULE = "training_program"
    ENTITY = "培训档案"
    OPERATION_TERM = "完成培训"
    ACTION_HOLD = None
    LIST_FIELDS = ["培训编号", "培训主题", "参与人员", "培训日期", "考核成绩", "培训讲师", "记录人", "备注说明"]
    REQUIRED_FIELDS = ["培训编号", "培训主题", "参与人员"]
    STATUS_ORDER = ["待培训", "已完成", "补考中", "已归档"]
    ACTION_RULES = {"完成培训": "已完成", "安排补考": "补考中", "归档记录": "已归档"}
    NEGATIVE_ACTIONS = []
