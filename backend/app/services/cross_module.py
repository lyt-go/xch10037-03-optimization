"""跨模块业务关联服务：实现放射源安全监管系统各模块间的数据贯通。

贯通链路清单（共18组）:
 1. 放射源转移申请 ↔ 源项档案 (transfer_apply.放射源编号 → source_register.源编码)
 2. 剂量监测数据 ↔ 放射源 (dose_monitor.监测点 → source_register 源编码匹配)
 3. 屏蔽检查结果 → 设备校准 (shield_inspect 屏蔽不足 → equipment_calib)
 4. 运输路线 ↔ 转移申请 (route_approval.转移编号 → transfer_apply.申请编号)
 5. 废源处理 ↔ 源项退役 (waste_manage.放射源编号 → source_retire.放射源编号)
 6. 异常事件 ↔ 放射源 (abnormal_event.关联源项 → source_register.源编码)
 7. 年度审查 ↔ 许可证核验 (annual_audit.单位编号 → license_check.证照编号)
 8. 运输包装 → 押运计划 (transport_package 不合格 → escort_plan 异常上报)
 9. 人员剂量 → 放射源 (personnel_dose 关联源项 → source_register)
10. 边界监测 → 剂量监测 (boundary_monitor 边界偏高 → dose_monitor 关联监测)
11. 异常事件 → 应急演练 (abnormal_event 场景匹配 → emergency_drill 演练场景)
12. 剂量监测 → 人员剂量 (dose_monitor 剂量偏高 → personnel_dose 对应人员)
13. 培训课程 → 应急演练 (training_program 培训主题 → emergency_drill 演练场景)
14. 应急物资 → 应急演练 (emergency_supply 物资 → emergency_drill 场景支撑)
15. 边界监测 → 放射源+屏蔽检查 (boundary_monitor 边界偏高 → source_register + shield_inspect)
16. 押运计划 → 运输路线+运输包装 (escort_plan → route_approval + transport_package)
17. 监管报告 → 多模块统计 (regulatory_report → 各模块状态汇总)
18. 源项退役 → 废源处理+转移申请 (source_retire → waste_manage + transfer_apply)
"""
from __future__ import annotations

from typing import Any

from app.store import store


class CrossModuleService:
    """跨模块业务关联查询服务。"""

    # ── 链路 1: 转移申请 ↔ 放射源档案 ──────────────────────────────
    @staticmethod
    def transfer_apply_with_source() -> list[dict[str, Any]]:
        """查询所有转移申请及其关联的放射源档案。"""
        result = []
        for transfer in store.rows("transfer_apply"):
            source_code = transfer.get("放射源编号", "")
            sources = store.find_by_field("source_register", "源编码", source_code)
            result.append({
                "transfer": transfer,
                "source": sources[0] if sources else None,
                "link_desc": f"转移申请 {transfer.get('申请编号')} 关联放射源 {source_code}",
            })
        return result

    @staticmethod
    def source_with_transfers(source_id: int) -> dict[str, Any]:
        """查询指定放射源的完整流转链路。"""
        source = store.find("source_register", source_id)
        if not source:
            return {"error": f"放射源 {source_id} 不存在"}
        source_code = source.get("源编码", "")
        transfers = store.find_by_field("transfer_apply", "放射源编号", source_code)
        shields = store.find_by_field("shield_inspect", "放射源编号", source_code)
        packages = store.find_by_field("transport_package", "放射源编号", source_code)
        events = store.find_by_field("abnormal_event", "关联源项", source_code)
        waste = store.find_by_field("waste_manage", "放射源编号", source_code)
        retirement = store.find_by_field("source_retire", "放射源编号", source_code)
        return {
            "source": source,
            "transfers": transfers,
            "shield_inspects": shields,
            "transport_packages": packages,
            "abnormal_events": events,
            "waste_records": waste,
            "retirement_plans": retirement,
        }

    # ── 链路 2: 剂量监测 ↔ 放射源 ──────────────────────────────────
    @staticmethod
    def dose_monitor_with_source() -> list[dict[str, Any]]:
        """查询所有剂量监测记录及其对应的放射源信息。"""
        result = []
        for dose in store.rows("dose_monitor"):
            monitor_point = dose.get("监测点", "")
            matched_sources = []
            for src in store.rows("source_register"):
                src_code = src.get("源编码", "")
                src_site = src.get("使用单位", "")
                if src_code in monitor_point or src_site in monitor_point:
                    matched_sources.append(src)
            result.append({
                "dose_record": dose,
                "matched_sources": matched_sources,
                "has_match": len(matched_sources) > 0,
            })
        return result

    # ── 链路 3: 屏蔽检查 → 设备校准 ─────────────────────────────────
    @staticmethod
    def shield_inspect_trigger_calibration() -> list[dict[str, Any]]:
        """查询屏蔽检查不足的记录，并查找对应的设备校准记录。"""
        result = []
        deficient_shields = [
            s for s in store.rows("shield_inspect")
            if s.get("status") in ("屏蔽不足", "已整改")
        ]
        for shield in deficient_shields:
            calibs = store.find_by_field_contains(
                "equipment_calib", "设备类型", shield.get("检查人", ""))
            result.append({
                "shield_inspect": shield,
                "related_calibs": calibs,
                "trigger_reason": f"屏蔽检查{shield.get('屏蔽评级')}触发设备校准需求",
            })
        return result

    # ── 链路 4: 运输路线 ↔ 转移申请 ─────────────────────────────────
    @staticmethod
    def route_with_transfer() -> list[dict[str, Any]]:
        """查询所有运输路线及其关联的转移申请。"""
        result = []
        for route in store.rows("route_approval"):
            transfer_code = route.get("转移编号", "")
            transfers = [
                t for t in store.rows("transfer_apply")
                if t.get("申请编号") == transfer_code
            ]
            escorts = [
                e for e in store.rows("escort_plan")
                if e.get("转移编号") == transfer_code
            ]
            result.append({
                "route": route,
                "transfer": transfers[0] if transfers else None,
                "escort_plans": escorts,
            })
        return result

    # ── 链路 5: 废源处理 ↔ 源项退役方案 ─────────────────────────────
    @staticmethod
    def waste_with_retirement() -> list[dict[str, Any]]:
        """查询废源处理记录及其对应的源项退役方案。"""
        result = []
        for waste in store.rows("waste_manage"):
            source_code = waste.get("放射源编号", "")
            retire_plans = store.find_by_field("source_retire", "放射源编号", source_code)
            source = store.find_by_field("source_register", "源编码", source_code)
            result.append({
                "waste_record": waste,
                "retirement_plans": retire_plans,
                "source_info": source[0] if source else None,
                "link_desc": f"废源 {source_code} 关联退役方案 {len(retire_plans)} 个",
            })
        return result

    # ── 链路 6: 异常事件 ↔ 放射源 ───────────────────────────────────
    @staticmethod
    def event_with_source() -> list[dict[str, Any]]:
        """查询异常事件及其关联的放射源档案。"""
        result = []
        for event in store.rows("abnormal_event"):
            source_code = event.get("关联源项", "")
            sources = store.find_by_field("source_register", "源编码", source_code)
            result.append({
                "event": event,
                "source": sources[0] if sources else None,
                "has_source": len(sources) > 0,
            })
        return result

    # ── 链路 7: 年度审查 ↔ 许可证核验 ────────────────────────────────
    @staticmethod
    def audit_with_license() -> list[dict[str, Any]]:
        """查询年度审查记录及其关联的许可证信息。"""
        result = []
        for audit in store.rows("annual_audit"):
            unit_code = audit.get("单位编号", "")
            licenses = store.find_by_field("license_check", "证照编号", unit_code)
            result.append({
                "audit": audit,
                "license": licenses[0] if licenses else None,
            })
        return result

    # ── 链路 8: 运输包装结果 → 押运计划 ──────────────────────────────
    @staticmethod
    def package_affect_escort() -> list[dict[str, Any]]:
        """查询运输包装不合格记录是否影响押运计划。"""
        result = []
        failed_packages = [
            p for p in store.rows("transport_package")
            if p.get("status") in ("不合格",)
        ]
        for pkg in failed_packages:
            source_code = pkg.get("放射源编号", "")
            transfers = store.find_by_field("transfer_apply", "放射源编号", source_code)
            for transfer in transfers:
                transfer_code = transfer.get("申请编号", "")
                escorts = store.find_by_field("escort_plan", "转移编号", transfer_code)
                result.append({
                    "package": pkg,
                    "transfer": transfer,
                    "escort_plans": escorts,
                    "risk": "包装不合格可能导致押运计划延期",
                })
        return result

    # ── 链路 9: 人员剂量 → 放射源使用单位 ────────────────────────────
    @staticmethod
    def personnel_dose_with_source_unit() -> list[dict[str, Any]]:
        """查询人员剂量超限记录及其关联的放射源使用信息。"""
        result = []
        exceeded = [
            p for p in store.rows("personnel_dose")
            if p.get("status") in ("剂量超限", "已处置")
        ]
        for person in exceeded:
            name = person.get("人员姓名", "")
            unit = ""
            # 从人员姓名中提取单位信息
            if "(" in name and ")" in name:
                unit = name[name.index("(") + 1:name.index(")")]
            matched_sources = []
            if unit:
                matched_sources = [
                    s for s in store.rows("source_register")
                    if unit in str(s.get("使用单位", ""))
                ]
            result.append({
                "personnel": person,
                "matched_sources": matched_sources,
                "unit": unit,
            })
        return result

    # ── 链路 10: 边界监测 → 剂量监测 ─────────────────────────────────
    @staticmethod
    def boundary_with_dose() -> list[dict[str, Any]]:
        """查询边界监测偏高记录及其关联的剂量监测数据。"""
        result = []
        elevated_boundaries = [
            b for b in store.rows("boundary_monitor")
            if b.get("status") in ("边界偏高", "已处置")
        ]
        for boundary in elevated_boundaries:
            area = boundary.get("监测区域", "")
            related_doses = store.find_by_field_contains("dose_monitor", "监测点", area[:4])
            result.append({
                "boundary": boundary,
                "related_doses": related_doses,
            })
        return result

    # ── 链路 11: 异常事件 → 应急演练 ─────────────────────────────────
    @staticmethod
    def event_with_drill() -> list[dict[str, Any]]:
        """查询异常事件及其匹配的应急演练（场景关联）。"""
        result = []
        for event in store.rows("abnormal_event"):
            source_code = event.get("关联源项", "")
            event_type = event.get("事件类型", "")
            matched_drills = []
            for drill in store.rows("emergency_drill"):
                drill_scenario = drill.get("演练场景", "")
                if source_code and source_code in drill_scenario:
                    matched_drills.append(drill)
                elif event_type == "辐射泄漏" and "辐射泄漏" in drill_scenario:
                    matched_drills.append(drill)
                elif event_type == "设备故障" and "卡源" in drill_scenario:
                    matched_drills.append(drill)
            result.append({
                "event": event,
                "matched_drills": matched_drills,
                "has_drill_match": len(matched_drills) > 0,
            })
        return result

    # ── 链路 12: 剂量监测 → 人员剂量 ─────────────────────────────────
    @staticmethod
    def dose_with_personnel() -> list[dict[str, Any]]:
        """查询剂量偏高监测点与对应操作人员剂量记录的关联。"""
        result = []
        high_dose = [
            d for d in store.rows("dose_monitor")
            if d.get("status") in ("剂量偏高", "已处置")
        ]
        for dose in high_dose:
            monitor_point = dose.get("监测点", "")
            related_personnel = []
            for person in store.rows("personnel_dose"):
                person_name = person.get("人员姓名", "")
                # 从监测点提取使用单位，匹配人员单位
                for src in store.rows("source_register"):
                    if src.get("源编码", "") in monitor_point:
                        unit = src.get("使用单位", "")
                        if unit and unit in person_name:
                            related_personnel.append(person)
                            break
            result.append({
                "dose_record": dose,
                "related_personnel": related_personnel,
                "has_personnel_match": len(related_personnel) > 0,
            })
        return result

    # ── 链路 13: 培训课程 → 应急演练 ──────────────────────────────────
    @staticmethod
    def training_with_drill() -> list[dict[str, Any]]:
        """查询培训课程与应急演练场景的对应关系。"""
        result = []
        for training in store.rows("training_program"):
            topic = training.get("培训主题", "")
            related_drills = []
            for drill in store.rows("emergency_drill"):
                drill_scenario = drill.get("演练场景", "")
                # 关键词匹配
                kw_pairs = [
                    ("Co-60", "Co-60"), ("Ir-192", "Ir-192"),
                    ("卡源", "卡源"), ("辐射泄漏", "辐射泄漏"),
                    ("应急", "应急"), ("探伤", "探伤"),
                ]
                for t_kw, d_kw in kw_pairs:
                    if t_kw in topic and d_kw in drill_scenario:
                        related_drills.append(drill)
                        break
            result.append({
                "training": training,
                "related_drills": related_drills,
                "has_drill_match": len(related_drills) > 0,
            })
        return result

    # ── 链路 14: 应急物资 → 应急演练 ──────────────────────────────────
    @staticmethod
    def supply_with_drill() -> list[dict[str, Any]]:
        """查询应急物资与应急演练的支撑关系。"""
        result = []
        for supply in store.rows("emergency_supply"):
            supply_name = supply.get("物资名称", "")
            related_drills = []
            for drill in store.rows("emergency_drill"):
                drill_scenario = drill.get("演练场景", "")
                # 物资-场景匹配规则
                match_rules = {
                    "个人辐射防护套装": ["辐射泄漏", "卡源"],
                    "铅砖": ["辐射泄漏", "屏蔽"],
                    "去污剂": ["辐射泄漏"],
                    "辐射屏蔽": ["辐射泄漏", "卡源"],
                }
                for name_key, scenario_kws in match_rules.items():
                    if name_key in supply_name:
                        for kw in scenario_kws:
                            if kw in drill_scenario:
                                related_drills.append(drill)
                                break
                        break
            result.append({
                "supply": supply,
                "related_drills": related_drills,
                "has_drill_match": len(related_drills) > 0,
            })
        return result

    # ── 链路 15: 边界监测 → 放射源+屏蔽检查 ────────────────────────────
    @staticmethod
    def boundary_with_source_and_shield() -> list[dict[str, Any]]:
        """边界偏高时同时查找关联放射源和屏蔽检查结果。"""
        result = []
        elevated = [
            b for b in store.rows("boundary_monitor")
            if b.get("status") in ("边界偏高", "已处置")
        ]
        for boundary in elevated:
            area = boundary.get("监测区域", "")
            related_sources = []
            related_shields = []
            for src in store.rows("source_register"):
                src_code = src.get("源编码", "")
                src_site = src.get("使用单位", "")
                if src_code in area or src_site in area:
                    related_sources.append(src)
            for src in related_sources:
                src_code = src.get("源编码", "")
                shields = store.find_by_field("shield_inspect", "放射源编号", src_code)
                related_shields.extend(shields)
            result.append({
                "boundary": boundary,
                "related_sources": related_sources,
                "related_shields": related_shields,
                "has_shield_issue": any(
                    s.get("status") == "屏蔽不足" for s in related_shields
                ),
            })
        return result

    # ── 链路 16: 押运计划 → 运输路线+运输包装 ────────────────────────────
    @staticmethod
    def escort_with_route_and_package() -> list[dict[str, Any]]:
        """查询押运计划与其关联的运输路线和运输包装完整链条。"""
        result = []
        for escort in store.rows("escort_plan"):
            transfer_code = escort.get("转移编号", "")
            routes = store.find_by_field("route_approval", "转移编号", transfer_code)
            # 通过转移申请找到放射源编号，再找运输包装
            transfers = [
                t for t in store.rows("transfer_apply")
                if t.get("申请编号") == transfer_code
            ]
            packages = []
            for t in transfers:
                source_code = t.get("放射源编号", "")
                pkgs = store.find_by_field("transport_package", "放射源编号", source_code)
                packages.extend(pkgs)
            result.append({
                "escort": escort,
                "routes": routes,
                "transfers": transfers,
                "packages": packages,
                "chain_complete": len(routes) > 0 and len(packages) > 0,
            })
        return result

    # ── 链路 17: 监管报告 → 多模块统计 ─────────────────────────────────
    @staticmethod
    def report_module_stats() -> list[dict[str, Any]]:
        """查询监管报告引用的各模块统计数据。"""
        result = []
        for report in store.rows("regulatory_report"):
            period = report.get("报告周期", "")
            # 统计各模块在报告周期内的数据
            module_summary = {}
            for mod_name in store.module_names():
                mod_rows = store.rows(mod_name)
                module_summary[mod_name] = {
                    "total": len(mod_rows),
                    "pending": sum(1 for r in mod_rows if r.get("pending")),
                    "abnormal": sum(1 for r in mod_rows if r.get("abnormal")),
                }
            result.append({
                "report": report,
                "period": period,
                "module_summary": module_summary,
            })
        return result

    # ── 链路 18: 源项退役 → 废源处理+转移申请 ───────────────────────────
    @staticmethod
    def retirement_with_waste_and_transfer() -> list[dict[str, Any]]:
        """查询源项退役方案与其关联的废源处理和转移申请全流程。"""
        result = []
        for retirement in store.rows("source_retire"):
            source_code = retirement.get("放射源编号", "")
            waste_records = store.find_by_field("waste_manage", "放射源编号", source_code)
            transfers = store.find_by_field("transfer_apply", "放射源编号", source_code)
            source_info = store.find_by_field("source_register", "源编码", source_code)
            result.append({
                "retirement": retirement,
                "waste_records": waste_records,
                "transfers": transfers,
                "source_info": source_info[0] if source_info else None,
                "full_chain": f"SOUR {source_code} → 退役方案({retirement.get('方案编号')}) → 废源处理({len(waste_records)}条) → 转移申请({len(transfers)}条)",
            })
        return result

    # ── 综合查询 ────────────────────────────────────────────────────
    @staticmethod
    def full_cross_report() -> dict[str, Any]:
        """生成完整的跨模块关联报告(18组)。"""
        return {
            "link_1_transfer_source": CrossModuleService.transfer_apply_with_source(),
            "link_2_dose_source": CrossModuleService.dose_monitor_with_source(),
            "link_3_shield_calib": CrossModuleService.shield_inspect_trigger_calibration(),
            "link_4_route_transfer": CrossModuleService.route_with_transfer(),
            "link_5_waste_retire": CrossModuleService.waste_with_retirement(),
            "link_6_event_source": CrossModuleService.event_with_source(),
            "link_7_audit_license": CrossModuleService.audit_with_license(),
            "link_8_package_escort": CrossModuleService.package_affect_escort(),
            "link_9_personnel_source": CrossModuleService.personnel_dose_with_source_unit(),
            "link_10_boundary_dose": CrossModuleService.boundary_with_dose(),
            "link_11_event_drill": CrossModuleService.event_with_drill(),
            "link_12_dose_personnel": CrossModuleService.dose_with_personnel(),
            "link_13_training_drill": CrossModuleService.training_with_drill(),
            "link_14_supply_drill": CrossModuleService.supply_with_drill(),
            "link_15_boundary_source_shield": CrossModuleService.boundary_with_source_and_shield(),
            "link_16_escort_route_package": CrossModuleService.escort_with_route_and_package(),
            "link_17_report_stats": CrossModuleService.report_module_stats(),
            "link_18_retire_waste_transfer": CrossModuleService.retirement_with_waste_and_transfer(),
        }

    @staticmethod
    def entity_cross_links(module: str, entry_id: int) -> dict[str, Any]:
        """查询指定实体在所有模块中的关联数据(增强版)。"""
        entry = store.find(module, entry_id)
        if not entry:
            return {"error": f"{module} {entry_id} 不存在"}
        result = {"entry": entry, "links": {}}

        # 源编码关联查询
        source_code = entry.get("源编码") or entry.get("放射源编号") or entry.get("关联源项")
        if source_code:
            for other_mod in store.module_names():
                if other_mod == module:
                    continue
                related = store.find_by_field(other_mod, "放射源编号", source_code)
                if related:
                    result["links"][other_mod] = related
                related2 = store.find_by_field(other_mod, "关联源项", source_code)
                if related2:
                    existing = result["links"].get(other_mod, [])
                    existing.extend(related2)
                    result["links"][other_mod] = existing

        # 转移编号/申请编号关联
        transfer_code = entry.get("申请编号") or entry.get("转移编号")
        if transfer_code:
            for other_mod in ["route_approval", "escort_plan", "transport_package"]:
                if other_mod == module:
                    continue
                related = store.find_by_field(other_mod, "转移编号", transfer_code)
                if related:
                    existing = result["links"].get(other_mod, [])
                    existing.extend(related)
                    result["links"][other_mod] = existing

        # 证照编号关联
        license_code = entry.get("证照编号") or entry.get("单位编号")
        if license_code:
            if module != "annual_audit":
                related = store.find_by_field("annual_audit", "单位编号", license_code)
                if related:
                    result["links"]["annual_audit"] = related
            if module != "license_check":
                related = store.find_by_field("license_check", "证照编号", license_code)
                if related:
                    result["links"]["license_check"] = related

        # 演练场景关联: 按放射源编号或场景关键词
        drill_scenario = entry.get("演练场景", "")
        if drill_scenario:
            for src in store.rows("source_register"):
                src_code = src.get("源编码", "")
                if src_code and src_code in drill_scenario:
                    result["links"]["source_register"] = [src]
            for event in store.rows("abnormal_event"):
                src_code = event.get("关联源项", "")
                if src_code and src_code in drill_scenario:
                    existing = result["links"].get("abnormal_event", [])
                    existing.append(event)
                    result["links"]["abnormal_event"] = existing

        # 源库编号关联
        vault_code = entry.get("源库编号", "")
        if vault_code:
            for drill in store.rows("emergency_drill"):
                if vault_code in drill.get("演练场景", ""):
                    result["links"]["emergency_drill"] = [drill]
            for supply in store.rows("emergency_supply"):
                if vault_code in supply.get("存放位置", ""):
                    result["links"]["emergency_supply"] = [supply]

        # 物资存放位置关联源库
        supply_location = entry.get("存放位置", "")
        if supply_location:
            for vault in store.rows("storage_vault"):
                vault_name = vault.get("源库名称", "")
                if vault_name and vault_name in supply_location:
                    result["links"]["storage_vault"] = [vault]

        return result


cross_module_service = CrossModuleService()