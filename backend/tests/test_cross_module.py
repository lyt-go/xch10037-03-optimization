"""跨模块业务关联测试：验证10组贯通链路和API读写完整性。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestCrossModuleLinks:
    """验证10组跨模块贯通链路的数据完整性。"""

    def test_link_1_transfer_with_source(self):
        """链路1: 转移申请 ↔ 放射源档案 —— SOUR-0001 应有转移记录关联。"""
        resp = client.get("/api/cross/transfer-with-source")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3, "至少应有3条转移申请关联记录"

        # 验证 TRAN-0001 明确关联 SOUR-0001
        tran1 = next((item for item in data if item["transfer"]["申请编号"] == "TRAN-0001"), None)
        assert tran1 is not None, "TRAN-0001 转移申请应存在"
        assert tran1["source"] is not None, "TRAN-0001 应关联到放射源"
        assert tran1["source"]["核素名称"] == "Co-60"

    def test_link_2_dose_with_source(self):
        """链路2: 剂量监测 ↔ 放射源 —— SOUR-0002 监测点剂量偏高应被关联。"""
        resp = client.get("/api/cross/dose-with-source")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 4, "至少应有4条剂量监测记录"

        # 至少有一笔关联到了放射源
        linked = [item for item in data if item["has_match"]]
        assert len(linked) >= 1, "至少应有1条剂量记录关联到放射源"

    def test_link_3_shield_calibration(self):
        """链路3: 屏蔽检查不足 → 触发设备校准关注。"""
        resp = client.get("/api/cross/shield-calibration")
        assert resp.status_code == 200
        data = resp.json()

        # SOUR-0002 屏蔽不足应被检出
        deficient = [item for item in data if item["shield_inspect"]["放射源编号"] == "SOUR-0002"]
        assert len(deficient) >= 1, "SOUR-0002 屏蔽不足应被检测到"

    def test_link_4_route_with_transfer(self):
        """链路4: 运输路线 ↔ 转移申请 —— ROUT-0001 关联 TRAN-0001。"""
        resp = client.get("/api/cross/route-with-transfer")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3, "至少应有3条路线方案"

        route1 = next((item for item in data if item["route"]["路线编号"] == "ROUT-0001"), None)
        assert route1 is not None
        assert route1["transfer"] is not None
        assert route1["transfer"]["申请编号"] == "TRAN-0001"

    def test_link_5_waste_with_retirement(self):
        """链路5: 废源处理 ↔ 退役方案 —— WAST-0001 关联 RETI-0001。"""
        resp = client.get("/api/cross/waste-with-retirement")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        waste1 = next((item for item in data if item["waste_record"]["记录编号"] == "WAST-0001"), None)
        assert waste1 is not None
        assert len(waste1["retirement_plans"]) >= 1

    def test_link_6_event_with_source(self):
        """链路6: 异常事件 ↔ 放射源 —— ABNO-0001 关联 SOUR-0001。"""
        resp = client.get("/api/cross/event-with-source")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        event1 = next((item for item in data if item["event"]["事件编号"] == "ABNO-0001"), None)
        assert event1 is not None
        assert event1["has_source"], "ABNO-0001 应关联放射源 SOUR-0001"

    def test_link_7_audit_with_license(self):
        """链路7: 年度审查 ↔ 许可证 —— ANNU-0001 关联 LICE-0001。"""
        resp = client.get("/api/cross/audit-with-license")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        audit1 = next((item for item in data if item["audit"]["审查编号"] == "ANNU-0001"), None)
        assert audit1 is not None
        assert audit1["license"] is not None

    def test_link_8_package_escort(self):
        """链路8: 运输包装不合格 → 影响押运计划。"""
        resp = client.get("/api/cross/package-escort")
        assert resp.status_code == 200
        data = resp.json()

        # TRAN-0002 包装不合格应被检测到
        failed = [item for item in data if item["package"]["包装编号"] == "TRAN-0002"]
        assert len(failed) >= 1, "TRAN-0002 包装不合格应被检出"

    def test_link_9_personnel_source(self):
        """链路9: 人员剂量超限 ↔ 使用单位关联。"""
        resp = client.get("/api/cross/personnel-source")
        assert resp.status_code == 200
        data = resp.json()

        # PERS-0002 剂量超限
        exceeded = [item for item in data if item["personnel"]["档案编号"] == "PERS-0002"]
        assert len(exceeded) >= 1

    def test_link_10_boundary_dose(self):
        """链路10: 边界监测偏高 ↔ 剂量监测。"""
        resp = client.get("/api/cross/boundary-dose")
        assert resp.status_code == 200
        data = resp.json()

        # 华东检测公司边界偏高
        east = [item for item in data if "华东检测" in item["boundary"]["监测区域"]]
        assert len(east) >= 1

    def test_full_report(self):
        """综合报告应包含全部18条链路."""
        resp = client.get("/api/cross/full-report")
        assert resp.status_code == 200
        data = resp.json()

        link_keys = [
            "link_1_transfer_source", "link_2_dose_source",
            "link_3_shield_calib", "link_4_route_transfer",
            "link_5_waste_retire", "link_6_event_source",
            "link_7_audit_license", "link_8_package_escort",
            "link_9_personnel_source", "link_10_boundary_dose",
            "link_11_event_drill", "link_12_dose_personnel",
            "link_13_training_drill", "link_14_supply_drill",
            "link_15_boundary_source_shield", "link_16_escort_route_package",
            "link_17_report_stats", "link_18_retire_waste_transfer",
        ]
        for key in link_keys:
            assert key in data, f"全量报告应包含 {key}"


class TestNewCrossModuleLinks:
    """验证新增8组(11-18)跨模块贯通链路。"""

    def test_link_11_event_drill(self):
        """链路11: 异常事件 → 应急演练 —— ABNO-0001 应匹配 SOUR-0001 演练。"""
        resp = client.get("/api/cross/event-drill")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3, "至少应有3条异常事件记录"

        matched = [item for item in data if item["has_drill_match"]]
        assert len(matched) >= 1, "至少应有1条异常事件匹配到应急演练"

    def test_link_12_dose_personnel(self):
        """链路12: 剂量监测 → 人员剂量 —— 剂量偏高应关联人员。"""
        resp = client.get("/api/cross/dose-personnel")
        assert resp.status_code == 200
        data = resp.json()

        high_dose_items = [
            item for item in data
            if item["dose_record"].get("status") == "剂量偏高"
        ]
        assert len(high_dose_items) >= 1, "应有剂量偏高记录"

    def test_link_13_training_drill(self):
        """链路13: 培训课程 → 应急演练 —— Co-60培训关联演练。"""
        resp = client.get("/api/cross/training-drill")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        co60_training = [
            item for item in data
            if "Co-60" in item["training"].get("培训主题", "")
        ]
        assert len(co60_training) >= 1

    def test_link_14_supply_drill(self):
        """链路14: 应急物资 → 应急演练。"""
        resp = client.get("/api/cross/supply-drill")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        matched = [item for item in data if item["has_drill_match"]]
        assert len(matched) >= 1, "至少应有1条物资匹配到演练"

    def test_link_15_boundary_source_shield(self):
        """链路15: 边界监测偏高 → 放射源+屏蔽检查。"""
        resp = client.get("/api/cross/boundary-source-shield")
        assert resp.status_code == 200
        data = resp.json()

        east = [
            item for item in data
            if "华东检测" in item["boundary"].get("监测区域", "")
        ]
        assert len(east) >= 1
        assert "related_sources" in east[0]
        assert "related_shields" in east[0]

    def test_link_16_escort_route_package(self):
        """链路16: 押运计划 → 运输路线+运输包装。"""
        resp = client.get("/api/cross/escort-route-package")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        esc1 = next((item for item in data if item["escort"]["押运编号"] == "ESCO-0001"), None)
        assert esc1 is not None
        assert len(esc1["routes"]) >= 1, "ESCO-0001 应有路线记录"

    def test_link_17_report_stats(self):
        """链路17: 监管报告 → 多模块统计。"""
        resp = client.get("/api/cross/report-stats")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        reg1 = next((item for item in data if item["report"]["报告编号"] == "REGU-0001"), None)
        assert reg1 is not None
        assert "module_summary" in reg1

    def test_link_18_retire_waste_transfer(self):
        """链路18: 源项退役 → 废源处理+转移申请。"""
        resp = client.get("/api/cross/retire-waste-transfer")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 3

        ret1 = next((item for item in data if item["retirement"]["方案编号"] == "RETI-0001"), None)
        assert ret1 is not None
        assert len(ret1["waste_records"]) >= 1, "RETI-0001 应关联废源处理记录"


class TestEntityCrossLinks:
    """验证单实体跨模块关联查询。"""

    def test_source_flow_complete(self):
        """SOUR-0001 应为完整的放射源。"""
        resp = client.get("/api/cross/source-flow/1")
        assert resp.status_code == 200
        data = resp.json()

        assert data["source"]["核素名称"] == "Co-60"
        assert len(data["transfers"]) >= 1, "Co-60 应有转移记录"
        assert len(data["shield_inspects"]) >= 1, "Co-60 应有屏蔽检查"
        assert len(data["abnormal_events"]) >= 1, "Co-60 应有异常事件记录"

    def test_entity_cross_links_source(self):
        """放射源实体的跨模块关联。"""
        resp = client.get("/api/cross/entity/source_register/1")
        assert resp.status_code == 200
        data = resp.json()
        assert "entry" in data
        assert "links" in data

    def test_entity_cross_links_transfer(self):
        """转移申请实体的跨模块关联。"""
        resp = client.get("/api/cross/entity/transfer_apply/1")
        assert resp.status_code == 200
        data = resp.json()
        assert data["entry"]["申请编号"] == "TRAN-0001"

    def test_entity_not_found(self):
        """不存在的实体应返回 404。"""
        resp = client.get("/api/cross/entity/source_register/9999")
        assert resp.status_code == 404


class TestBusinessLogic:
    """验证业务读写流程。"""

    def test_health(self):
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["ok"] is True

    def test_overview_includes_cross_summary(self):
        resp = client.get("/api/overview")
        assert resp.status_code == 200
        data = resp.json()
        assert "cards" in data
        assert "modules" in data
        assert "cross_summary" in data, "概览应包含跨模块异常汇总"

    def test_list_source_register(self):
        resp = client.get("/api/source_register?size=200")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 5

    def test_list_transfer_apply(self):
        resp = client.get("/api/transfer_apply?size=200")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 4

    def test_create_and_action_flow(self):
        """登记 → 查询 → 动作 完整流程."""
        # 登记新的放射源
        create_resp = client.post("/api/source_register", json={
            "values": {
                "源编码": "SOUR-TEST-01",
                "核素名称": "Cs-137 测试源",
                "活度值": "1.0×10^9 Bq",
                "类别等级": "V类",
                "生产厂家": "测试厂",
                "出厂日期": "2026-11-01",
                "使用单位": "测试实验室",
                "备注说明": "测试用例",
            },
        })
        assert create_resp.status_code == 200
        result = create_resp.json()
        assert result["ok"] is True
        new_id = result["entry"]["id"]

        # 查询
        get_resp = client.get(f"/api/source_register/{new_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["源编码"] == "SOUR-TEST-01"

        # 执行动作：确认入库
        action_resp = client.post(f"/api/source_register/{new_id}/actions", json={
            "action": "确认入库",
        })
        assert action_resp.status_code == 200
        assert action_resp.json()["ok"] is True

        # 再次查询确认状态变化
        get2_resp = client.get(f"/api/source_register/{new_id}")
        assert get2_resp.json()["status"] == "已入库"

    def test_seed_data_integrity(self):
        """种子数据完整性: 关键跨模块引用字段已填充。"""
        modules_to_check = {
            "source_register": {"field": "源编码", "prefix": "SOUR-"},
            "transfer_apply": {"field": "申请编号", "prefix": "TRAN-"},
            "dose_monitor": {"field": "记录编号", "prefix": "DOSE-"},
            "shield_inspect": {"field": "检查编号", "prefix": "SHIE-"},
            "waste_manage": {"field": "记录编号", "prefix": "WAST-"},
            "license_check": {"field": "证照编号", "prefix": "LICE-"},
            "route_approval": {"field": "路线编号", "prefix": "ROUT-"},
            "escort_plan": {"field": "押运编号", "prefix": "ESCO-"},
            "annual_audit": {"field": "审查编号", "prefix": "ANNU-"},
            "abnormal_event": {"field": "事件编号", "prefix": "ABNO-"},
            "source_retire": {"field": "方案编号", "prefix": "RETI-"},
        }
        for module, check in modules_to_check.items():
            resp = client.get(f"/api/{module}?size=200")
            assert resp.status_code == 200
            items = resp.json()["items"]
            assert len(items) >= 2, f"{module} 至少应有2条种子数据"
            # 关键字段非空且有业务含义（非样例占位）
            for item in items:
                val = item.get(check["field"], "")
                assert val, f"{module} 的 {check['field']} 不应为空"
                assert "样例" not in str(val), f"{module} 不应有样例占位值: {val}"