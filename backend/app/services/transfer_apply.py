"""转移申请领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class TransferApplyService(BaseModuleService):
    MODULE = "transfer_apply"
    ENTITY = "转移申请"
    OPERATION_TERM = "审批通过"
    ACTION_HOLD = None
    LIST_FIELDS = ["申请编号", "放射源编号", "转入单位", "转出单位", "转移原因", "预计日期", "申请人", "备注说明"]
    REQUIRED_FIELDS = ["申请编号", "放射源编号", "转入单位"]
    STATUS_ORDER = ["待审批", "已批准", "转移中", "已确认"]
    ACTION_RULES = {"审批通过": "已批准", "开始转移": "转移中", "确认到达": "已确认"}
    NEGATIVE_ACTIONS = []
