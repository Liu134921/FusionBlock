<script setup>
import { onMounted, ref } from 'vue'

const data = ref(null)
const failed = ref(false)

onMounted(async () => {
  try {
    const r = await fetch('/FusionBlock/latest.json', { cache: 'no-cache' })
    if (!r.ok) throw new Error(String(r.status))
    data.value = await r.json()
  } catch (e) {
    failed.value = true
  }
})
</script>

<template>
  <div class="br">
    <p v-if="failed" class="br-hint">构建数据暂不可用，稍后再试。</p>
    <p v-else-if="!data" class="br-hint">正在加载最新构建数据…</p>
    <template v-else>
      <div class="br-ver">
        最新构建版本 <b>{{ data.version }}</b>
      </div>
      <table class="br-tbl">
        <thead>
          <tr><th>产物</th><th>行数</th><th>体积</th></tr>
        </thead>
        <tbody>
          <tr v-for="(v, k) in data.files" :key="k">
            <td class="mono">FusionBlock-{{ k }}.txt</td>
            <td>{{ v.lines.toLocaleString() }}</td>
            <td>{{ v.mb }} MB</td>
          </tr>
        </tbody>
      </table>
      <p v-if="data.check" class="br-check">
        体检：<template v-for="(v, k) in data.check" :key="k">
          <b>{{ k }}</b> 严重 {{ v.severe }} / 关注 {{ v.watch }} / 功能域 {{ v.known_func ?? 0 }}
        </template>
      </p>
      <p class="br-note">数据由 CI 每次构建写入 latest.json，本页实时读取。</p>
    </template>
  </div>
</template>

<style scoped>
.br {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 16px 20px;
  margin: 14px 0;
}
.br-hint {
  margin: 0;
  font-size: 13px;
  color: var(--vp-c-text-3);
}
.br-ver {
  font-size: 14px;
  color: var(--vp-c-text-2);
  margin-bottom: 12px;
}
.br-ver b {
  color: var(--vp-c-brand-1);
  font-family: var(--vp-font-family-mono);
  font-weight: 600;
}
.br-tbl {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
.br-tbl th,
.br-tbl td {
  text-align: left;
  padding: 7px 10px;
  border-bottom: 1px solid var(--vp-c-divider);
}
.br-tbl th {
  font-size: 11px;
  font-family: var(--vp-font-family-mono);
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--vp-c-text-3);
}
.br-tbl td.mono {
  font-family: var(--vp-font-family-mono);
  font-size: 12px;
  color: var(--vp-c-text-1);
}
.br-tbl tr:last-child td {
  border-bottom: none;
}
.br-check {
  margin: 12px 0 0;
  font-size: 13px;
  color: var(--vp-c-text-2);
}
.br-check b {
  color: var(--vp-c-text-1);
  font-weight: 600;
}
.br-note {
  margin: 8px 0 0;
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
</style>
