"""运输包装领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class TransportPackageService(BaseModuleService):
    MODULE = "transport_package"
    ENTITY = "包装记录"
    OPERATION_TERM = "确认合格"
    ACTION_HOLD = None
    LIST_FIELDS = ["包装编号", "放射源编号", "包装类型", "表面剂量", "运输指数", "密封检测", "检查人", "检查日期"]
    REQUIRED_FIELDS = ["包装编号", "放射源编号", "包装类型"]
    STATUS_ORDER = ["待检查", "检查合格", "不合格", "已重包装"]
    ACTION_RULES = {"确认合格": "检查合格", "标记不合格": "不合格", "重新包装": "已重包装"}
    NEGATIVE_ACTIONS = []
