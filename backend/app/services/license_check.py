"""许可证核验领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class LicenseCheckService(BaseModuleService):
    MODULE = "license_check"
    ENTITY = "许可证记录"
    OPERATION_TERM = "核验通过"
    ACTION_HOLD = None
    LIST_FIELDS = ["证照编号", "持证单位", "许可范围", "有效期至", "核验结果", "核验人", "核验日期", "备注说明"]
    REQUIRED_FIELDS = ["证照编号", "持证单位", "许可范围"]
    STATUS_ORDER = ["待核验", "核验通过", "即将到期", "已过期"]
    ACTION_RULES = {"核验通过": "核验通过", "到期提醒": "即将到期", "标记过期": "已过期"}
    NEGATIVE_ACTIONS = []
