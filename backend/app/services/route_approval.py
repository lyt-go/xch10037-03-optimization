"""运输路线领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RouteApprovalService(BaseModuleService):
    MODULE = "route_approval"
    ENTITY = "路线方案"
    OPERATION_TERM = "提交审批"
    ACTION_HOLD = None
    LIST_FIELDS = ["路线编号", "转移编号", "途经节点", "预计时长", "应急联络", "安保措施", "编制人", "编制日期"]
    REQUIRED_FIELDS = ["路线编号", "转移编号", "途经节点"]
    STATUS_ORDER = ["编制中", "已提交", "已批准", "已变更"]
    ACTION_RULES = {"提交审批": "已提交", "批准路线": "已批准", "变更路线": "已变更"}
    NEGATIVE_ACTIONS = []
