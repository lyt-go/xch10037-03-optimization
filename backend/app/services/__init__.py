"""领域服务注册表：通用资源路由按模块 key 分派到独立业务服务。"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.services.source_register import SourceRegisterService
from app.services.transfer_apply import TransferApplyService
from app.services.dose_monitor import DoseMonitorService
from app.services.shield_inspect import ShieldInspectService
from app.services.personnel_dose import PersonnelDoseService
from app.services.storage_vault import StorageVaultService
from app.services.emergency_drill import EmergencyDrillService
from app.services.waste_manage import WasteManageService
from app.services.license_check import LicenseCheckService
from app.services.transport_package import TransportPackageService
from app.services.route_approval import RouteApprovalService
from app.services.escort_plan import EscortPlanService
from app.services.annual_audit import AnnualAuditService
from app.services.equipment_calib import EquipmentCalibService
from app.services.abnormal_event import AbnormalEventService
from app.services.training_program import TrainingProgramService
from app.services.source_retire import SourceRetireService
from app.services.boundary_monitor import BoundaryMonitorService
from app.services.emergency_supply import EmergencySupplyService
from app.services.regulatory_report import RegulatoryReportService

SERVICES: dict[str, BaseModuleService] = {
    "source_register": SourceRegisterService(),
    "transfer_apply": TransferApplyService(),
    "dose_monitor": DoseMonitorService(),
    "shield_inspect": ShieldInspectService(),
    "personnel_dose": PersonnelDoseService(),
    "storage_vault": StorageVaultService(),
    "emergency_drill": EmergencyDrillService(),
    "waste_manage": WasteManageService(),
    "license_check": LicenseCheckService(),
    "transport_package": TransportPackageService(),
    "route_approval": RouteApprovalService(),
    "escort_plan": EscortPlanService(),
    "annual_audit": AnnualAuditService(),
    "equipment_calib": EquipmentCalibService(),
    "abnormal_event": AbnormalEventService(),
    "training_program": TrainingProgramService(),
    "source_retire": SourceRetireService(),
    "boundary_monitor": BoundaryMonitorService(),
    "emergency_supply": EmergencySupplyService(),
    "regulatory_report": RegulatoryReportService(),
}


def service_for(module: str) -> BaseModuleService | None:
    return SERVICES.get(module)
