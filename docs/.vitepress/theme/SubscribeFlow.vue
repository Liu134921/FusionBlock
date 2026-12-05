<script setup>
// 订阅之后发生什么：固定地址 + CI 定时重建 + AdGuard 自取
const nodes = [
  {
    t: '地址固定',
    d: '七条订阅地址永久不变，加一次就行。',
    icon: '§'
  },
  {
    t: 'CI 每 8 小时重建',
    d: '拉取上游 → 合并去重 → 体检，每次构建写入 latest.json。',
    icon: '⟳'
  },
  {
    t: 'AdGuard 自取',
    d: '列表头声明 Expires: 7 days，取用节奏由 AdGuard 决定。',
    icon: '↓'
  },
  {
    t: '拦截生效',
    d: '遇到误杀不用改本地，修复会顺着白名单自动下发。',
    icon: '✓'
  }
]
</script>

<template>
  <div class="fl">
    <template v-for="(n, i) in nodes" :key="n.t">
      <div class="fl-node">
        <div class="fl-icon">{{ n.icon }}</div>
        <div class="fl-t">{{ n.t }}</div>
        <div class="fl-d">{{ n.d }}</div>
      </div>
      <div v-if="i < nodes.length - 1" class="fl-arrow">→</div>
    </template>
  </div>
</template>

<style scoped>
.fl {
  display: flex;
  align-items: stretch;
  gap: 4px;
  flex-wrap: wrap;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 14px 12px;
  margin: 14px 0;
}
.fl-node {
  flex: 1 1 150px;
  min-width: 140px;
  padding: 4px 6px;
}
.fl-icon {
  width: 26px;
  height: 26px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  background: var(--vp-c-brand-soft);
  border: 1px solid var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  font-size: 14px;
  font-weight: 700;
  margin-bottom: 8px;
}
.fl-t {
  font-size: 13px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.fl-d {
  margin-top: 4px;
  font-size: 12px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
}
.fl-arrow {
  align-self: center;
  color: var(--vp-c-brand-1);
  font-size: 15px;
  flex: none;
  padding: 0 2px;
}
</style>
