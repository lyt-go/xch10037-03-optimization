"""应急演练领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EmergencyDrillService(BaseModuleService):
    MODULE = "emergency_drill"
    ENTITY = "演练记录"
    OPERATION_TERM = "确认合格"
    ACTION_HOLD = None
    LIST_FIELDS = ["演练编号", "演练场景", "参与人员", "演练评估", "改进措施", "演练日期", "记录人", "备注说明"]
    REQUIRED_FIELDS = ["演练编号", "演练场景", "参与人员"]
    STATUS_ORDER = ["已演练", "评估合格", "需改进", "已改进"]
    ACTION_RULES = {"确认合格": "评估合格", "标记改进": "需改进", "改进完成": "已改进"}
    NEGATIVE_ACTIONS = []
