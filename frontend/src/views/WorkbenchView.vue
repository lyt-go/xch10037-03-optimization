<template>
  <section class="page" :data-module="meta.key">
    <header class="page-head">
      <div>
        <h2>{{ meta.name }}</h2>
        <p class="page-desc">{{ meta.desc }}</p>
      </div>
      <div class="page-actions">
        <button class="btn primary" data-testid="open-create" type="button" @click="openCreate">
          登记{{ meta.entity }}
        </button>
        <button class="btn" data-testid="export" type="button" @click="exportRows">
          导出{{ meta.name }}清单
        </button>
      </div>
    </header>

    <div class="stat-row">
      <article v-for="item in stats" :key="item.label" class="stat-card">
        <span class="stat-label">{{ item.label }}</span>
        <strong class="stat-value">{{ item.value }}</strong>
      </article>
    </div>

    <p class="status-legend">
      <span v-for="item in statusSummary" :key="item.status" class="legend-item">
        {{ item.status }}：{{ item.count }}
      </span>
    </p>

    <form class="filter-bar" @submit.prevent="reload">
      <label v-for="field in filterFields" :key="field" class="filter-item">
        <span>{{ field }}</span>
        <input v-model="filters[field]" :data-testid="`filter-${field}`" :placeholder="`按${field}检索`" />
      </label>
      <button class="btn" data-testid="query" type="submit">查询</button>
      <button class="btn ghost" data-testid="reset" type="button" @click="resetFilters">重置条件</button>
    </form>

    <div class="table-scroll"><table class="data-table">
      <thead>
        <tr>
          <th v-for="column in meta.fields" :key="column">{{ column }}</th>
          <th>当前状态</th>
          <th>可执行动作</th>
          <th>关联信息</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="String(row.id)" :data-testid="`row-${row.id}`" :data-status="String(row.status)">
          <td v-for="column in meta.fields" :key="column">{{ row[column] ?? '—' }}</td>
          <td>{{ row.status }}</td>
          <td class="row-actions">
            <button
              v-for="action in meta.actions"
              :key="action"
              class="link"
              type="button"
              :data-testid="`action-${row.id}-${action}`"
              @click="runAction(action, row)"
            >
              {{ action }}
            </button>
          </td>
          <td>
            <button
              class="link"
              type="button"
              :data-testid="`cross-link-${row.id}`"
              @click="viewCrossLinks(row)"
            >
              查看关联
            </button>
          </td>
        </tr>
        <tr v-if="!rows.length">
          <td :colspan="meta.fields.length + 3" class="empty-state">
            暂无{{ meta.name }}数据，可先登记{{ meta.entity }}
          </td>
        </tr>
      </tbody>
    </table></div>

    <!-- 登记弹窗 -->
    <div v-if="showCreate" class="modal-backdrop" data-testid="create-modal">
      <form class="modal" @submit.prevent="submitCreate">
        <h3>登记{{ meta.entity }}</h3>
        <label v-for="field in meta.fields" :key="field" class="create-field">
          <span>{{ field }}</span>
          <input v-model="createValues[field]" :data-testid="`create-${field}`" :required="meta.fields.slice(0, 3).includes(field)" />
        </label>
        <div class="page-actions">
          <button class="btn" type="button" @click="showCreate = false">取消</button>
          <button class="btn primary" data-testid="submit-create" type="submit" :disabled="creating">
            {{ creating ? '提交中…' : '确认登记' }}
          </button>
        </div>
      </form>
    </div>

    <!-- 跨模块关联查看弹窗 -->
    <div v-if="showCrossLinks" class="modal-backdrop" data-testid="cross-modal">
      <div class="modal cross-modal">
        <h3>关联数据 — {{ selectedEntryName }}</h3>
        <div v-if="crossLinksLoading" class="cross-loading">加载关联数据中...</div>
        <div v-else-if="crossLinksError" class="error-text">{{ crossLinksError }}</div>
        <div v-else>
          <div v-if="!Object.keys(crossLinksData.links || {}).length" class="empty-state">
            暂未发现跨模块关联数据
          </div>
          <div v-for="(records, moduleKey) in crossLinksData.links" :key="moduleKey" class="cross-section">
            <h4 class="cross-module-title">关联模块：{{ getModuleName(moduleKey) || moduleKey }}</h4>
            <table class="data-table cross-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>状态</th>
                  <th>关键字段</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="rec in (records as any[])" :key="rec.id">
                  <td>{{ rec.id }}</td>
                  <td>{{ rec.status }}</td>
                  <td>{{ summarizeRecord(rec) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        <div class="page-actions">
          <button class="btn" type="button" @click="showCrossLinks = false">关闭</button>
          <button
            v-if="meta.key === 'source_register'"
            class="btn primary"
            type="button"
            @click="viewSourceFlow"
          >
            完整流转链路
          </button>
        </div>
      </div>
    </div>

    <footer class="page-foot">
      <span>共 {{ total }} 条{{ meta.name }}记录</span>
      <span v-if="errorMessage" class="error-text">{{ errorMessage }}</span>
    </footer>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import {
  createEntry,
  downloadEntries,
  listEntries,
  loadEntityCrossLinks,
  loadSourceFlow,
  moduleMeta,
  runAction as applyAction,
} from '@/api/backend-service'
import type { EntityCrossLinks, EntryRow } from '@/data/types'
import { MODULE_BY_KEY } from '@/data/modules'

const props = defineProps<{ moduleKey: string }>()
const meta = moduleMeta(props.moduleKey)
const rows = ref<EntryRow[]>([])
const total = ref(0)
const errorMessage = ref('')
const filters = ref<Record<string, string>>({})
const filterFields = meta.fields.slice(0, 3)
const showCreate = ref(false)
const creating = ref(false)
const createValues = ref<Record<string, string>>({})

// 跨模块关联状态
const showCrossLinks = ref(false)
const crossLinksLoading = ref(false)
const crossLinksError = ref('')
const crossLinksData = ref<EntityCrossLinks>({ entry: null, links: {} })
const selectedEntryName = ref('')
const selectedEntryId = ref(0)

const stats = computed(() => [
  { label: meta.metrics[0], value: total.value },
  { label: meta.metrics[1], value: rows.value.filter((row) => row.status === meta.statuses[1]).length },
  {
    label: meta.metrics[2],
    value: rows.value.filter((row) => row.status === (meta.statuses.includes('已确认') ? '已确认' : meta.statuses[meta.statuses.length - 1])).length,
  },
])
const statusSummary = computed(() =>
  meta.statuses.map((status) => ({
    status,
    count: rows.value.filter((row) => String(row.status) === status).length,
  })),
)

function resetFilters() {
  filters.value = {}
  void reload()
}

async function exportRows() {
  errorMessage.value = ''
  try {
    await downloadEntries(meta.key, filters.value)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '导出失败'
  }
}

function openCreate() {
  createValues.value = Object.fromEntries(meta.fields.map((field) => [field, '']))
  errorMessage.value = ''
  showCreate.value = true
}

async function submitCreate() {
  creating.value = true
  errorMessage.value = ''
  try {
    const result = await createEntry(meta.key, createValues.value)
    if (!result.ok) throw new Error(result.message)
    showCreate.value = false
    await reload()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '登记失败'
  } finally {
    creating.value = false
  }
}

async function runAction(action: string, row: EntryRow) {
  errorMessage.value = ''
  try {
    const result = await applyAction(meta.key, Number(row.id), action)
    if (!result.ok) throw new Error(result.message)
    await reload()
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '操作失败'
  }
}

/** 打开跨模块关联面板 */
async function viewCrossLinks(row: EntryRow) {
  showCrossLinks.value = true
  crossLinksLoading.value = true
  crossLinksError.value = ''
  selectedEntryId.value = Number(row.id)
  selectedEntryName.value = `${meta.entity} #${row.id} (${String((row as Record<string, unknown>)[meta.fields[0]] || '')})`
  try {
    crossLinksData.value = await loadEntityCrossLinks(meta.key, Number(row.id))
  } catch (error) {
    crossLinksError.value = error instanceof Error ? error.message : '关联查询失败'
  } finally {
    crossLinksLoading.value = false
  }
}

/** 查看放射源完整流转链路 */
async function viewSourceFlow() {
  crossLinksLoading.value = true
  crossLinksError.value = ''
  try {
    const flowData = await loadSourceFlow(selectedEntryId.value) as Record<string, unknown>
    const links: Record<string, unknown[]> = {}
    for (const [key, value] of Object.entries(flowData)) {
      if (key !== 'source' && Array.isArray(value) && (value as unknown[]).length > 0) {
        links[key] = value as unknown[]
      }
    }
    crossLinksData.value = {
      entry: flowData.source as EntryRow | null,
      links: links as Record<string, EntryRow[]>,
    }
  } catch (error) {
    crossLinksError.value = error instanceof Error ? error.message : '流转链路查询失败'
  } finally {
    crossLinksLoading.value = false
  }
}

function getModuleName(key: string): string {
  const m = MODULE_BY_KEY.get(key)
  return m ? m.name : key
}

function summarizeRecord(rec: Record<string, unknown>): string {
  const fields = Object.keys(rec).filter(
    (k) => k !== 'id' && k !== 'status' && k !== 'pending' && k !== 'abnormal'
  )
  const first = fields[0] || ''
  return `${first}: ${String(rec[first] || '—')}`
}

let requestNumber = 0
async function reload() {
  const current = ++requestNumber
  errorMessage.value = ''
  try {
    const payload = await listEntries(meta.key, filters.value)
    if (current !== requestNumber) return
    rows.value = payload.items
    total.value = payload.total
  } catch (error) {
    if (current === requestNumber) errorMessage.value = error instanceof Error ? error.message : '业务列表读取失败'
  }
}

onMounted(reload)
</script>