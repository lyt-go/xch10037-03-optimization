"""放射源登记领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class SourceRegisterService(BaseModuleService):
    MODULE = "source_register"
    ENTITY = "放射源档案"
    OPERATION_TERM = "确认入库"
    ACTION_HOLD = None
    LIST_FIELDS = ["源编码", "核素名称", "活度值", "类别等级", "生产厂家", "出厂日期", "使用单位", "备注说明"]
    REQUIRED_FIELDS = ["源编码", "核素名称", "活度值"]
    STATUS_ORDER = ["待登记", "已入库", "使用中", "已退役"]
    ACTION_RULES = {"确认入库": "已入库", "标记使用": "使用中", "退役归档": "已退役"}
    NEGATIVE_ACTIONS = []
