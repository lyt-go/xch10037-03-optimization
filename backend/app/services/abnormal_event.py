"""异常事件领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class AbnormalEventService(BaseModuleService):
    MODULE = "abnormal_event"
    ENTITY = "事件记录"
    OPERATION_TERM = "开始调查"
    ACTION_HOLD = None
    LIST_FIELDS = ["事件编号", "关联源项", "事件类型", "事件描述", "处置措施", "处置结果", "上报人", "上报时间"]
    REQUIRED_FIELDS = ["事件编号", "关联源项", "事件类型"]
    STATUS_ORDER = ["已上报", "调查中", "已处置", "已关闭"]
    ACTION_RULES = {"开始调查": "调查中", "处置完成": "已处置", "关闭事件": "已关闭"}
    NEGATIVE_ACTIONS = []
