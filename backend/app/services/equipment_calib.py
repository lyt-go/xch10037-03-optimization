"""设备校准领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EquipmentCalibService(BaseModuleService):
    MODULE = "equipment_calib"
    ENTITY = "校准记录"
    OPERATION_TERM = "确认合格"
    ACTION_HOLD = None
    LIST_FIELDS = ["校准编号", "设备编号", "设备类型", "校准标准", "校准结果", "下次校准", "校准人", "校准日期"]
    REQUIRED_FIELDS = ["校准编号", "设备编号", "设备类型"]
    STATUS_ORDER = ["待校准", "校准合格", "校准偏差", "已停用"]
    ACTION_RULES = {"确认合格": "校准合格", "标记偏差": "校准偏差", "停用设备": "已停用"}
    NEGATIVE_ACTIONS = ["停用设备"]
