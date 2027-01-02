<script setup>
import { computed } from 'vue'
import { latestSnapshot } from './useLatest'

const data = latestSnapshot

const GROUPS = [
  { id: 'Ads', name: '广告' },
  { id: 'Privacy', name: '隐私' },
  { id: 'Phishing', name: '钓鱼' },
  { id: 'Malware', name: '恶意软件' },
  { id: 'Annoyance', name: '骚扰' },
]

const rows = computed(() => GROUPS.map((g) => ({
  id: g.id,
  name: g.name,
  neon: data && data.files ? data.files[g.id + '-Neon'] : null,
  helium: data && data.files ? data.files[g.id + '-Helium'] : null,
})))

const severe = computed(() => {
  const check = data && data.check
  if (!check) return null
  return Object.values(check).reduce((sum, item) => sum + (item.severe || 0), 0)
})
</script>

<template>
  <div v-if="data" class="bs">
    <div class="bs-head">
      <span class="bs-version">{{ data.version }}</span>
      <span v-if="severe && severe > 0" class="bs-status">体检有 {{ severe }} 个严重项</span>
    </div>

    <table class="bs-table" aria-label="各列表条目数与体积">
      <thead>
        <tr>
          <th scope="col">分类</th>
          <th scope="col">Neon</th>
          <th scope="col">Helium</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, i) in rows" :key="row.id" :style="{ '--i': i }">
          <th scope="row">{{ row.name }}</th>
          <td v-for="(item, idx) in [row.neon, row.helium]" :key="idx">
            <template v-if="item">
              <span class="bs-num">{{ item.rules.toLocaleString('en-US') }}</span>
              <span class="bs-sub">条目 · {{ item.mb }} MB</span>
            </template>
            <span v-else class="bs-sub">—</span>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.bs {
  margin: 20px 0 8px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
  animation: bs-in 420ms var(--ease-open) both;
}

.bs-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 6px 16px;
  padding: 14px 18px;
  border-bottom: 1px solid var(--vp-c-divider);
}

.bs-version {
  font-family: var(--vp-font-family-mono);
  font-size: 14px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}

.bs-status {
  font-size: 13px;
  color: var(--vp-c-red-1);
}

.bs-table {
  display: table;
  width: 100%;
  margin: 0;
  border-collapse: collapse;
  font-size: 13px;
}

.bs-table th,
.bs-table td {
  padding: 11px 18px;
  border: 0;
  text-align: left;
  vertical-align: middle;
  background: transparent;
}

.bs-table thead th {
  padding-top: 11px;
  padding-bottom: 10px;
  font-size: 13px;
  font-weight: 500;
  color: var(--vp-c-text-3);
  border-bottom: 1px solid var(--vp-c-divider);
}

.bs-table tbody tr {
  animation: bs-row-in 380ms var(--ease-open) both;
  animation-delay: calc(var(--i, 0) * 32ms + 80ms);
}

.bs-table tbody tr + tr th,
.bs-table tbody tr + tr td {
  border-top: 1px solid var(--vp-c-divider);
}

.bs-table tbody th {
  width: 1%;
  font-weight: 600;
  color: var(--vp-c-text-1);
  white-space: nowrap;
}

.bs-num {
  display: block;
  font-family: var(--vp-font-family-mono);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.45;
  color: var(--vp-c-text-1);
  font-variant-numeric: tabular-nums;
}

.bs-sub {
  display: block;
  margin-top: 1px;
  font-size: 13px;
  line-height: 1.4;
  color: var(--vp-c-text-2);
  white-space: nowrap;
}

@keyframes bs-in {
  from { opacity: 0; transform: translate3d(0, 10px, 0); }
  to { opacity: 1; transform: none; }
}

@keyframes bs-row-in {
  from { opacity: 0; transform: translate3d(0, 7px, 0); }
  to { opacity: 1; transform: none; }
}

@media (max-width: 520px) {
  .bs-head {
    padding: 12px 12px;
  }

  .bs-table th,
  .bs-table td {
    padding: 10px 10px;
  }

  .bs-num {
    font-size: 13px;
  }

  .bs-sub {
    font-size: 13px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .bs,
  .bs-table tbody tr {
    animation: none;
  }
}
</style>
