"""Durable module records; a write transaction holds its snapshot through validation."""

from contextlib import closing, contextmanager
from contextvars import ContextVar
import json
import os
from pathlib import Path
import sqlite3

from app.seed import SEED_ROWS


class Store:
    def __init__(self):
        self.path = Path(os.environ.get("WORKBENCH_DB", "runtime/workbench.sqlite3"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.active = ContextVar("workbench_transaction", default=None)
        with closing(self.connect()) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS modules (name TEXT PRIMARY KEY, records TEXT NOT NULL)"
            )
            db.executemany(
                "INSERT OR IGNORE INTO modules VALUES (?,?)",
                [
                    (name, json.dumps(rows, ensure_ascii=False))
                    for name, rows in SEED_ROWS.items()
                ],
            )

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    @contextmanager
    def edit(self, module):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            records = self.read(db, module)
            token = self.active.set((db, module, records))
            try:
                yield
                db.execute(
                    "UPDATE modules SET records=? WHERE name=?",
                    (json.dumps(records, ensure_ascii=False), module),
                )
            finally:
                self.active.reset(token)

    @staticmethod
    def read(db, module):
        row = db.execute(
            "SELECT records FROM modules WHERE name=?", (module,)
        ).fetchone()
        return json.loads(row[0]) if row else []

    def module_names(self):
        return sorted(SEED_ROWS)

    def rows(self, module):
        active = self.active.get()
        if active:
            db, current, records = active
            return records if module == current else self.read(db, module)
        with closing(self.connect()) as db:
            return self.read(db, module)

    def find(self, module, entry_id):
        return next((row for row in self.rows(module) if row["id"] == entry_id), None)

    # ── 跨模块查询方法 ──────────────────────────────────────────────

    def find_by_field(self, module: str, field: str, value: str) -> list[dict]:
        """按任意字段值查找记录，支持跨模块关联。"""
        return [
            row for row in self.rows(module)
            if str(row.get(field, "")) == value
        ]

    def find_by_field_contains(self, module: str, field: str, value: str) -> list[dict]:
        """按字段值模糊查找记录。"""
        return [
            row for row in self.rows(module)
            if value.casefold() in str(row.get(field, "")).casefold()
        ]

    def cross_lookup(self, source_module: str, source_field: str,
                     target_module: str, target_field: str) -> dict[str, list[dict]]:
        """双向跨模块关联查询：返回 source 记录及其关联的 target 记录列表。"""
        source_rows = self.rows(source_module)
        target_rows = self.rows(target_module)
        result = {}
        for src in source_rows:
            key = str(src.get(source_field, ""))
            if key:
                related = [
                    tgt for tgt in target_rows
                    if str(tgt.get(target_field, "")) == key
                ]
                if related:
                    result[str(src.get("id", ""))] = related
        return result

    def chain_query(self, chain: list[tuple[str, str, str, str]]) -> list[dict]:
        """执行跨模块链式查询。
        每项：(源模块, 源字段, 目标模块, 目标字段)
        从第一个模块开始，顺序查找关联记录。
        返回最后一层匹配到的所有目标记录。
        """
        if not chain:
            return []
        current_field = chain[0][1]
        current_values = {str(r.get(current_field, "")) for r in self.rows(chain[0][0]) if r.get(current_field)}
        for src_mod, src_fld, tgt_mod, tgt_fld in chain:
            tgt_rows = self.rows(tgt_mod)
            matched = [
                r for r in tgt_rows
                if str(r.get(tgt_fld, "")) in current_values
            ]
            current_values = {str(r.get(src_fld if src_mod == tgt_mod else tgt_fld, "")) for r in matched}
        return matched

    # ── 统计方法 ────────────────────────────────────────────────────

    def module_stats(self, module: str) -> dict:
        """获取单个模块的完整统计信息。"""
        rows = self.rows(module)
        statuses = {}
        for r in rows:
            s = r.get("status", "未知")
            statuses[s] = statuses.get(s, 0) + 1
        return {
            "module": module,
            "total": len(rows),
            "pending": sum(1 for r in rows if r.get("pending")),
            "abnormal": sum(1 for r in rows if r.get("abnormal")),
            "by_status": statuses,
        }

    def all_module_stats(self) -> dict[str, dict]:
        """获取所有模块的统计信息。"""
        return {name: self.module_stats(name) for name in self.module_names()}

    def find_related(self, module: str, entry_id: int) -> dict:
        """查找一条记录在所有模块中的关联信息。
        
        返回结构中包含：
        - entry: 本记录
        - related: { 模块名: [关联记录列表] }
        - links: [{ from_module, from_field, to_module, to_field, records }]
        """
        entry = self.find(module, entry_id)
        if entry is None:
            return {"entry": None, "related": {}, "links": []}

        # 定义跨模块关联规则
        LINK_RULES = [
            # 放射源编号关联
            (None, "放射源编号", None),
            # 源编码关联
            (None, "源编码", None),
            # 转移编号关联
            (None, "转移编号", None),
            # 申请编号关联
            (None, "申请编号", None),
            # 记录编号关联
            (None, "记录编号", None),
            # 证照编号 <-> 单位编号
            ("证照编号", "单位编号", None),
            # 源库编号
            (None, "源库编号", None),
            # 方案编号
            (None, "方案编号", None),
        ]

        links = []
        for entry_field, target_field_hint, _ in LINK_RULES:
            val = str(entry.get(entry_field or "", ""))
            if not val:
                continue
            for other_mod in self.module_names():
                if other_mod == module:
                    continue
                other_rows = self.rows(other_mod)
                if not other_rows:
                    continue
                # 尝试在目标模块中查找匹配字段
                for row in other_rows:
                    matched = False
                    for fld in row:
                        if fld in ("id", "status", "pending", "abnormal"):
                            continue
                        if str(row.get(fld, "")) == val:
                            # 进一步过滤：排除明显不是关联字段的匹配（如日期、通用描述）
                            if any(kw in str(row.get(fld, "")).casefold() for kw in ["样例", "example"]):
                                continue
                            matched = True
                            field_name = fld
                            break
                    if matched:
                        existing = next((l for l in links if l["to_module"] == row.get("")), None)
                        if existing is None:
                            links.append({
                                "from_module": module,
                                "from_field": entry_field or "id",
                                "from_value": val,
                                "to_module": other_mod,
                                "to_field": field_name,
                                "records": [row],
                            })
                        break

        # 简化：按业务域分类查找
        related = self._find_cross_links(module, entry)
        return {"entry": entry, "related": related, "links": links}

    def _find_cross_links(self, module: str, entry: dict) -> dict[str, list[dict]]:
        """按业务域规则查找跨模块关联记录(增强版)。"""
        result = {}
        # 放射源编号域: source_register 的源编码被其他模块引用
        source_code = entry.get("源编码") or entry.get("放射源编号")
        if source_code:
            for other_mod in self.module_names():
                if other_mod == module:
                    continue
                # 尝试多种可能的关联字段名
                for fld in ("放射源编号", "关联源项"):
                    related = self.find_by_field(other_mod, fld, source_code)
                    if related:
                        existing = result.get(other_mod, [])
                        existing.extend(related)
                        result[other_mod] = existing
                # 模糊匹配: 某些字段包含源编码引用
                for row in self.rows(other_mod):
                    for fld in ("演练场景", "监测点", "存放位置", "备注说明"):
                        if source_code in str(row.get(fld, "")):
                            existing = result.get(other_mod, [])
                            if row not in existing:
                                existing.append(row)
                                result[other_mod] = existing

        # 转移编号域: transfer_apply 的申请编号被运输路线/押运计划/运输包装引用
        transfer_code = entry.get("申请编号") or entry.get("转移编号")
        if transfer_code:
            for other_mod in ["route_approval", "escort_plan", "transport_package"]:
                if other_mod == module:
                    continue
                related = self.find_by_field(other_mod, "转移编号", transfer_code)
                if related:
                    result[other_mod] = related

        # 证照编号域: license_check 的证照编号被年度审查引用
        license_code = entry.get("证照编号") or entry.get("单位编号")
        if license_code:
            for other_mod in ["annual_audit"]:
                if other_mod == module:
                    continue
                related = self.find_by_field(other_mod, "单位编号", license_code)
                if related:
                    result[other_mod] = related
            # 反向: 年度审查的单位编号也关联许可证
            if module == "annual_audit":
                related = self.find_by_field("license_check", "证照编号", license_code)
                if related:
                    result["license_check"] = related

        # 关联源项域: source_register 被异常事件和演练引用
        related_field = entry.get("关联源项")
        if related_field:
            for other_mod in ("source_register", "emergency_drill"):
                if other_mod == module:
                    continue
                # 源编码精确匹配
                related = self.find_by_field(other_mod, "源编码" if other_mod == "source_register" else "演练场景", related_field)
                if related:
                    result[other_mod] = related
                # 演练场景模糊匹配
                if other_mod == "emergency_drill":
                    for row in self.rows(other_mod):
                        if related_field in str(row.get("演练场景", "")):
                            existing = result.get(other_mod, [])
                            if row not in existing:
                                existing.append(row)
                                result[other_mod] = existing

        # 源库编号关联: storage_vault 被演练、物资、监测引用
        vault_code = entry.get("源库编号")
        if vault_code:
            for other_mod in ("emergency_drill", "emergency_supply", "dose_monitor"):
                if other_mod == module:
                    continue
                search_field = {"emergency_drill": "演练场景", "emergency_supply": "存放位置", "dose_monitor": "监测点"}.get(other_mod, "")
                if search_field:
                    for row in self.rows(other_mod):
                        if vault_code in str(row.get(search_field, "")):
                            existing = result.get(other_mod, [])
                            if row not in existing:
                                existing.append(row)
                                result[other_mod] = existing

        # 设备编号关联: equipment_calib 被屏蔽检查引用
        device_code = entry.get("设备编号")
        if device_code:
            for other_mod in ("shield_inspect",):
                if other_mod == module:
                    continue
                related = self.find_by_field(other_mod, "检查编号", device_code)
                if related:
                    result[other_mod] = related

        return result

    def overview(self):
        with closing(self.connect()) as db:
            modules = []
            for key, encoded in db.execute(
                "SELECT name, records FROM modules ORDER BY name"
            ):
                rows = json.loads(encoded)
                modules.append(
                    dict(
                        name=key,
                        created=len(rows),
                        pending=sum(bool(r.get("pending")) for r in rows),
                        abnormal=sum(bool(r.get("abnormal")) for r in rows),
                    )
                )
        cards = [{"label": "业务模块", "value": len(modules)}]
        for field, label in [
            ("created", "记录总数"),
            ("pending", "待处理"),
            ("abnormal", "异常量"),
        ]:
            cards.append({"label": label, "value": sum(row[field] for row in modules)})
        return {"cards": cards, "modules": modules}


store = Store()
