<script setup>
import { ref } from 'vue'
import { withBase } from 'vitepress'
import { ADBLOCK, EXTRA_FORMATS, ITEMS, useCopy, useLive } from './links'

/* Adguard / DNS / HOSTS 三组直接展开，代理客户端的 rule-set 收在末尾的可展开分组里 */
const groups = [
  {
    id: 'adblock',
    name: 'AdGuard / Adblock 格式',
    line: '写成 ||域名^，带 ## 元素隐藏和 @@ 例外。四份各管一段，覆盖面最全。',
    ids: ADBLOCK
  },
  {
    id: 'dns',
    name: 'DNS 格式',
    line: '域名层那一包：AdGuard Home、AdGuard DNS、iOS 的 DNS filters 吃 AdGuard 语法这份，dnsmasq / OpenWrt / SmartDNS 吃 address=/域名/# 那份。同一批域名，两种写法。',
    ids: ['DNS', 'dnsmasq']
  },
  {
    id: 'hosts',
    name: 'HOSTS 格式',
    line: '0.0.0.0 域名，给 AdAway、Pi-hole、本地 hosts 拼接。还是那批域名层的第三种写法。',
    ids: ['hosts']
  }
]

const { meta } = useLive()
const { copied, copy } = useCopy()
const more = ref(false)
</script>

<template>
  <div class="fl">
    <section v-for="g in groups" :key="g.id" class="fl-group">
      <div class="fl-head">
        <h3 class="fl-title">{{ g.name }}</h3>
        <p class="fl-line">{{ g.line }}</p>
      </div>
      <div class="fl-row" v-for="id in g.ids" :key="id">
        <div class="fl-info">
          <span class="fl-name">{{ ITEMS[id].label }}</span>
          <span class="fl-note">{{ ITEMS[id].note }}</span>
        </div>
        <div class="fl-url">{{ ITEMS[id].url }}</div>
        <div class="fl-side">
          <span class="fl-meta">{{ meta(id) }}</span>
          <button
            type="button"
            class="fl-copy"
            :class="{ done: copied === ITEMS[id].url }"
            @click="copy(ITEMS[id].url)"
          >
            {{ copied === ITEMS[id].url ? '已复制' : '复制链接' }}
          </button>
        </div>
      </div>
    </section>

    <section class="fl-group fl-fold">
      <button type="button" class="fl-toggle" :aria-expanded="more" @click="more = !more">
        <span class="fl-caret">{{ more ? '▾' : '▸' }}</span>
        <span class="fl-toggle-name">其它格式：Clash / mihomo、Surge、Quantumult X</span>
        <span class="fl-toggle-hint">同样是那批域名层的 rule-set，点开展开地址</span>
      </button>
      <div v-show="more" class="fl-panel">
        <div class="fl-row" v-for="id in EXTRA_FORMATS" :key="id">
          <div class="fl-info">
            <span class="fl-name">{{ ITEMS[id].label }}</span>
            <span class="fl-note">{{ ITEMS[id].note }}</span>
          </div>
          <div class="fl-url">{{ ITEMS[id].url }}</div>
          <div class="fl-side">
            <span class="fl-meta">{{ meta(id) }}</span>
            <button
              type="button"
              class="fl-copy"
              :class="{ done: copied === ITEMS[id].url }"
              @click="copy(ITEMS[id].url)"
            >
              {{ copied === ITEMS[id].url ? '已复制' : '复制链接' }}
            </button>
          </div>
        </div>
        <p class="fl-panel-foot">
          各工具的挂法见<a class="fl-link" :href="withBase('/guide/clients.html')">其它客户端</a>。
        </p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.fl {
  margin: 18px 0 6px;
}
.fl-group {
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  margin-bottom: 14px;
  overflow: hidden;
}
.fl-head {
  padding: 14px 18px 12px;
  border-bottom: 1px solid var(--vp-c-divider);
}
.fl-title {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  color: var(--vp-c-brand-1);
  border-top: none;
}
.fl-line {
  margin: 6px 0 0;
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--vp-c-text-2);
}
.fl-row {
  display: grid;
  grid-template-columns: minmax(150px, 200px) 1fr auto;
  gap: 10px 14px;
  align-items: center;
  padding: 12px 18px;
}
.fl-row + .fl-row {
  border-top: 1px solid var(--vp-c-divider);
}
.fl-info {
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.fl-name {
  font-family: var(--vp-font-family-mono);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--vp-c-text-1);
  word-break: break-all;
}
.fl-note {
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
.fl-url {
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  line-height: 1.6;
  color: var(--vp-c-text-2);
  word-break: break-all;
}
.fl-side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 6px;
}
.fl-meta {
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}
.fl-copy {
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  border-radius: 6px;
  min-height: 30px;
  padding: 0 12px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.fl-copy:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.fl-copy.done {
  background: var(--vp-c-brand-soft);
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.fl-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  width: 100%;
  border: none;
  background: transparent;
  padding: 14px 18px;
  cursor: pointer;
  text-align: left;
}
.fl-caret {
  color: var(--vp-c-brand-1);
  font-size: 12px;
}
.fl-toggle-name {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.fl-toggle-hint {
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
.fl-toggle:hover .fl-toggle-name {
  color: var(--vp-c-brand-1);
}
.fl-panel {
  border-top: 1px solid var(--vp-c-divider);
}
.fl-panel-foot {
  margin: 0;
  padding: 10px 18px 14px;
  font-size: 12.5px;
  color: var(--vp-c-text-3);
  border-top: 1px solid var(--vp-c-divider);
}
.fl-link {
  color: var(--vp-c-brand-1);
  text-decoration: none;
}
.fl-link:hover {
  text-decoration: underline;
}
@media (max-width: 768px) {
  .fl-row {
    grid-template-columns: 1fr;
  }
  .fl-side {
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
  }
}
</style>
