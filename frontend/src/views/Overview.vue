<template>
  <section class="page">
    <header class="page-head">
      <div>
        <h2>运营概览</h2>
        <p class="page-desc">汇总各业务模块的关键指标，先看总量再看异常。</p>
      </div>
    </header>
    <p v-if="state === 'error'" role="alert">概览暂时无法读取。 <button class="btn" @click="reload">重试</button></p>
    <p v-else-if="state === 'loading'" role="status">正在读取概览…</p>
    <div v-if="state === 'ready'" class="stat-row">
      <article v-for="card in cards" :key="card.label" class="stat-card">
        <span class="stat-label">{{ card.label }}</span>
        <strong class="stat-value">{{ card.value }}</strong>
      </article>
    </div>
    <!-- 跨模块异常汇总 -->
    <div v-if="state === 'ready' && crossSummary" class="cross-summary-section">
      <h3 class="section-title">跨模块异常汇总</h3>
      <div class="stat-row">
        <article v-for="item in crossSummaryItems" :key="item.label" class="stat-card stat-card-warn">
          <span class="stat-label">{{ item.label }}</span>
          <strong class="stat-value" :class="{ 'stat-warn': item.value > 0 }">{{ item.value }}</strong>
        </article>
      </div>
    </div>

    <div v-if="state === 'ready'" class="table-scroll"><table class="data-table">
      <thead>
        <tr><th>业务模块</th><th>记录总数</th><th>待处理</th><th>异常量</th></tr>
      </thead>
      <tbody>
        <tr v-for="row in moduleRows" :key="row.name">
          <td>{{ row.name }}</td>
          <td>{{ row.created }}</td>
          <td>{{ row.pending }}</td>
          <td>{{ row.abnormal }}</td>
        </tr>
      </tbody>
    </table></div>
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref, computed } from 'vue'

import { fetchJson } from '@/api/client'

type Overview = {
  cards: { label: string; value: number }[]
  modules: { name: string; created: number; pending: number; abnormal: number }[]
  cross_summary?: Record<string, number>
}

const cards = ref<Overview['cards']>([])
const moduleRows = ref<Overview['modules']>([])
const crossSummary = ref<Record<string, number> | null>(null)

const CROSS_SUMMARY_LABELS: Record<string, string> = {
  shield_deficient: '屏蔽不足',
  package_failed: '包装不合格',
  dose_high: '剂量偏高',
  personnel_exceeded: '人员剂量超限',
  boundary_high: '边界偏高',
  license_expiring: '许可证即将到期',
}

const crossSummaryItems = computed(() => {
  if (!crossSummary.value) return []
  return Object.entries(crossSummary.value).map(([key, value]) => ({
    label: CROSS_SUMMARY_LABELS[key] || key,
    value,
  }))
})

const state = ref<'loading' | 'ready' | 'error'>('loading')
async function reload() {
  state.value = 'loading'
  try {
    const payload = await fetchJson<Overview>('/api/overview')
    cards.value = payload.cards
    moduleRows.value = payload.modules
    crossSummary.value = payload.cross_summary || null
    state.value = 'ready'
  } catch {
    state.value = 'error'
  }
}
onMounted(reload)
</script>
