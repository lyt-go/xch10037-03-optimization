"""屏蔽检查领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class ShieldInspectService(BaseModuleService):
    MODULE = "shield_inspect"
    ENTITY = "检查记录"
    OPERATION_TERM = "确认合格"
    ACTION_HOLD = None
    LIST_FIELDS = ["检查编号", "放射源编号", "屏蔽材料", "屏蔽厚度", "泄漏检测", "屏蔽评级", "检查人", "检查日期"]
    REQUIRED_FIELDS = ["检查编号", "放射源编号", "屏蔽材料"]
    STATUS_ORDER = ["已检查", "屏蔽合格", "屏蔽不足", "已整改"]
    ACTION_RULES = {"确认合格": "屏蔽合格", "标记不足": "屏蔽不足", "整改完成": "已整改"}
    NEGATIVE_ACTIONS = []
