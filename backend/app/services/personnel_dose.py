"""人员剂量领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PersonnelDoseService(BaseModuleService):
    MODULE = "personnel_dose"
    ENTITY = "剂量档案"
    OPERATION_TERM = "确认安全"
    ACTION_HOLD = None
    LIST_FIELDS = ["档案编号", "人员姓名", "季度剂量", "年度剂量", "剂量限值", "超出预警", "记录人", "记录日期"]
    REQUIRED_FIELDS = ["档案编号", "人员姓名", "季度剂量"]
    STATUS_ORDER = ["已记录", "剂量安全", "剂量超限", "已处置"]
    ACTION_RULES = {"确认安全": "剂量安全", "标记超限": "剂量超限", "处置完成": "已处置"}
    NEGATIVE_ACTIONS = []
