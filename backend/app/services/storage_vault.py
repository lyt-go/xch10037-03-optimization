"""源库管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class StorageVaultService(BaseModuleService):
    MODULE = "storage_vault"
    ENTITY = "源库档案"
    OPERATION_TERM = "确认登记"
    ACTION_HOLD = None
    LIST_FIELDS = ["源库编号", "源库名称", "存储容量", "防护等级", "监控状态", "管理员", "登记人", "备注说明"]
    REQUIRED_FIELDS = ["源库编号", "源库名称", "存储容量"]
    STATUS_ORDER = ["待登记", "运行中", "维护中", "已关闭"]
    ACTION_RULES = {"确认登记": "运行中", "安排维护": "维护中", "关闭源库": "已关闭"}
    NEGATIVE_ACTIONS = []
