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
      <span class="bs-version">
        <span class="bs-label">版本</span>{{ data.version }}
      </span>
      <span
        v-if="severe !== null"
        class="bs-status"
        :class="{ bad: severe > 0 }"
      >{{ severe > 0 ? `体检有 ${severe} 个严重项` : '体检无严重项' }}</span>
    </div>

    <table class="bs-table" aria-label="各列表条目数与体积">
      <thead>
        <tr>
          <th scope="col">分类</th>
          <th scope="col">Neon 完整版</th>
          <th scope="col">Helium 轻量版</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in rows" :key="row.id">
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
  font-size: 13px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}

.bs-label {
  margin-right: 8px;
  font-family: var(--vp-font-family-base);
  font-size: 12px;
  font-weight: 400;
  color: var(--vp-c-text-3);
}

.bs-status {
  font-size: 12px;
  color: var(--vp-c-text-3);
}

.bs-status.bad {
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
  padding: 10px 18px;
  border: 0;
  text-align: left;
  vertical-align: middle;
  background: transparent;
}

.bs-table thead th {
  padding-top: 11px;
  padding-bottom: 9px;
  font-size: 12px;
  font-weight: 500;
  color: var(--vp-c-text-3);
  border-bottom: 1px solid var(--vp-c-divider);
}

.bs-table tbody tr + tr th,
.bs-table tbody tr + tr td {
  border-top: 1px solid var(--vp-c-divider);
}

.bs-table tbody th {
  width: 20%;
  font-weight: 600;
  color: var(--vp-c-text-1);
  white-space: nowrap;
}

.bs-table td {
  width: 40%;
}

.bs-num {
  display: block;
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 600;
  line-height: 1.4;
  color: var(--vp-c-text-1);
  font-variant-numeric: tabular-nums;
}

.bs-sub {
  display: block;
  margin-top: 1px;
  font-size: 12px;
  line-height: 1.4;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}

@media (max-width: 520px) {
  .bs-head {
    padding: 12px 14px;
  }

  .bs-table th,
  .bs-table td {
    padding: 9px 12px;
  }

  .bs-table thead th {
    font-size: 11.5px;
  }

  .bs-table tbody th {
    width: 18%;
  }

  .bs-num {
    font-size: 12px;
  }

  .bs-sub {
    font-size: 11.5px;
  }
}
</style>
