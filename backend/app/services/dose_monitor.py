"""剂量监测领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class DoseMonitorService(BaseModuleService):
    MODULE = "dose_monitor"
    ENTITY = "剂量记录"
    OPERATION_TERM = "确认正常"
    ACTION_HOLD = None
    LIST_FIELDS = ["记录编号", "监测点", "剂量率", "累计剂量", "剂量限值", "监测方法", "监测人", "监测日期"]
    REQUIRED_FIELDS = ["记录编号", "监测点", "剂量率"]
    STATUS_ORDER = ["已监测", "剂量正常", "剂量偏高", "已处置"]
    ACTION_RULES = {"确认正常": "剂量正常", "标记偏高": "剂量偏高", "处置完成": "已处置"}
    NEGATIVE_ACTIONS = []
