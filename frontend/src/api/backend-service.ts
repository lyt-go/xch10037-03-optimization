import { request } from './client'
import { moduleMeta } from '@/data/modules'
import type { ActionResult, CrossModuleResult, EntityCrossLinks, EntryRow, OverviewResult, PageResult } from '@/data/types'

export { moduleMeta }

export async function listEntries(
  key: string,
  filters: Record<string, string> = {},
): Promise<PageResult> {
  const query = new URLSearchParams(filters)
  query.set('size', '200')
  const items: EntryRow[] = []
  for (let page = 1; ; page++) {
    query.set('page', String(page))
    const response = await request(`/api/${key}?${query}`)
    if (!response.ok) throw new Error('业务数据读取失败')
    const result: PageResult = await response.json()
    items.push(...result.items)
    if (!result.items.length || items.length >= result.total) {
      return { ...result, items, total: items.length }
    }
  }
}

export async function createEntry(
  key: string,
  values: Record<string, string>,
): Promise<ActionResult> {
  const response = await request(`/api/${key}`, {
    method: 'POST',
    body: JSON.stringify({ values }),
  })
  return await response.json()
}

export async function runAction(
  key: string,
  id: number,
  action: string,
): Promise<ActionResult> {
  const response = await request(`/api/${key}/${id}/actions`, {
    method: 'POST',
    body: JSON.stringify({ action }),
  })
  return await response.json()
}

export async function downloadEntries(
  key: string,
  filters: Record<string, string> = {},
): Promise<void> {
  const query = new URLSearchParams(filters).toString()
  const response = await request(`/api/${key}/export?${query}`)
  if (!response.ok) throw new Error('业务数据导出失败')
  const url = URL.createObjectURL(await response.blob())
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = `${key}.csv`
  document.body.appendChild(anchor)
  anchor.click()
  document.body.removeChild(anchor)
  URL.revokeObjectURL(url)
}

export async function loadOverview(): Promise<OverviewResult> {
  const response = await request('/api/overview')
  if (!response.ok) throw new Error('运营概览读取失败')
  return await response.json()
}

// ── 跨模块关联查询 ──────────────────────────────────────────────────

export async function loadCrossReport(): Promise<CrossModuleResult> {
  const response = await request('/api/cross/full-report')
  if (!response.ok) throw new Error('跨模块关联报告读取失败')
  return await response.json()
}

export async function loadEntityCrossLinks(module: string, id: number): Promise<EntityCrossLinks> {
  const response = await request(`/api/cross/entity/${module}/${id}`)
  if (!response.ok) throw new Error('实体关联查询失败')
  return await response.json()
}

export async function loadSourceFlow(sourceId: number): Promise<Record<string, unknown>> {
  const response = await request(`/api/cross/source-flow/${sourceId}`)
  if (!response.ok) throw new Error('放射源流转链路查询失败')
  return await response.json()
}

/** 跨模块查询标签：对应后端各链路 */
export const CROSS_LABELS: Record<string, string> = {
  'link_1_transfer_source': '转移申请 ↔ 放射源档案',
  'link_2_dose_source': '剂量监测 ↔ 放射源',
  'link_3_shield_calib': '屏蔽检查 → 设备校准',
  'link_4_route_transfer': '运输路线 ↔ 转移申请',
  'link_5_waste_retire': '废源处理 ↔ 退役方案',
  'link_6_event_source': '异常事件 ↔ 放射源',
  'link_7_audit_license': '年度审查 ↔ 许可证',
  'link_8_package_escort': '运输包装 → 押运计划',
  'link_9_personnel_source': '人员剂量 → 使用单位',
  'link_10_boundary_dose': '边界监测 ↔ 剂量监测',
  'link_11_event_drill': '异常事件 → 应急演练',
  'link_12_dose_personnel': '剂量监测 → 人员剂量',
  'link_13_training_drill': '培训课程 → 应急演练',
  'link_14_supply_drill': '应急物资 → 应急演练',
  'link_15_boundary_source_shield': '边界监测 → 放射源+屏蔽检查',
  'link_16_escort_route_package': '押运计划 → 运输路线+包装',
  'link_17_report_stats': '监管报告 → 多模块统计',
  'link_18_retire_waste_transfer': '源项退役 → 废源处理+转移'
}
