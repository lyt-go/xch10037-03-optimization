# 放射源安全监管与流转追踪系统

辐射安全监管员、使用单位和运输方共同管理放射源流转信息，追踪源项转移记录，核查辐射监测数据后按法规生成监管档案。

界面使用 Vue 3 + Vite + TypeScript，服务使用 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              18个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 放射源登记 | `source_register` | 放射源档案 | 源编码、核素名称、活度值 |
| 转移申请 | `transfer_apply` | 转移申请 | 申请编号、放射源编号、转入单位 |
| 剂量监测 | `dose_monitor` | 剂量记录 | 记录编号、监测点、剂量率 |
| 屏蔽检查 | `shield_inspect` | 检查记录 | 检查编号、放射源编号、屏蔽材料 |
| 人员剂量 | `personnel_dose` | 剂量档案 | 档案编号、人员姓名、季度剂量 |
| 源库管理 | `storage_vault` | 源库档案 | 源库编号、源库名称、存储容量 |
| 应急演练 | `emergency_drill` | 演练记录 | 演练编号、演练场景、参与人员 |
| 废源处理 | `waste_manage` | 废源记录 | 记录编号、放射源编号、退役原因 |
| 许可证核验 | `license_check` | 许可证记录 | 证照编号、持证单位、许可范围 |
| 运输包装 | `transport_package` | 包装记录 | 包装编号、放射源编号、包装类型 |
| 运输路线 | `route_approval` | 路线方案 | 路线编号、转移编号、途经节点 |
| 押运计划 | `escort_plan` | 押运记录 | 押运编号、转移编号、押运人员 |
| 年度审查 | `annual_audit` | 审查记录 | 审查编号、单位编号、审查类型 |
| 设备校准 | `equipment_calib` | 校准记录 | 校准编号、设备编号、设备类型 |
| 异常事件 | `abnormal_event` | 事件记录 | 事件编号、关联源项、事件类型 |
| 培训课程 | `training_program` | 培训档案 | 培训编号、培训主题、参与人员 |
| 源项退役 | `source_retire` | 退役方案 | 方案编号、放射源编号、退役方式 |
| 边界监测 | `boundary_monitor` | 边界记录 | 记录编号、监测区域、边界剂量 |
| 应急物资 | `emergency_supply` | 物资档案 | 物资编号、物资名称、规格型号 |
| 监管报告 | `regulatory_report` | 报告档案 | 报告编号、报告周期、源项总数 |

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 各模块的校验和状态流转位于对应的服务文件中。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。
