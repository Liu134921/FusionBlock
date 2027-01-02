<script setup>
import { ref } from 'vue'
import { ADBLOCK, NEON, HELIUM, SCRIPT, subscribeUrl, useCopy, useLive } from './links'

const { meta } = useLive()
const { copied, copy } = useCopy()
const mode = ref('neon')

function urlParts(url) {
  const parts = url.split('/')
  return parts.map((part, i) => i < parts.length - 1 ? part + '/' : part)
}
</script>

<template>
  <div class="fb-install">
    <svg class="fb-atom-defs" aria-hidden="true" focusable="false">
      <symbol id="fb-neon" viewBox="0 0 24 24">
        <rect x="4.2" y="4.2" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
        <rect x="13" y="4.2" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
        <rect x="4.2" y="13" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
        <rect x="13" y="13" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
      </symbol>
      <symbol id="fb-helium" viewBox="0 0 24 24">
        <g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12.7 19a2 2 0 0 0 1.4-.6l6.2-6.2a6 6 0 0 0-8.5-8.5L5.6 9.9A2 2 0 0 0 5 11.3V18a1 1 0 0 0 1 1z"/>
          <path d="M16 8 2 22"/>
          <path d="M17.5 15H9"/>
        </g>
      </symbol>
      <symbol id="fb-lithium" viewBox="0 0 24 24">
        <g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <rect x="2.8" y="7.5" width="16.2" height="9" rx="2.2"/>
          <path d="M19 10.5h1.3a.9.9 0 0 1 .9.9v1.2a.9.9 0 0 1-.9.9H19"/>
          <path d="M7 11v2M10.5 11v2M14 11v2"/>
        </g>
      </symbol>
    </svg>
    <div class="il-tabs" role="group" aria-label="选择列表版本">
      <button
        type="button"
        class="il-tab"
        :aria-pressed="mode === 'neon'"
        @click="mode = 'neon'"
      >
        <span class="il-atom il-atom-neon" aria-hidden="true"><svg class="atom-svg" viewBox="0 0 24 24" focusable="false"><use href="#fb-neon"/></svg></span>
        <span class="il-tab-text">
          <span class="il-tab-name">Neon</span>
        </span>
      </button>

      <button
        type="button"
        class="il-tab"
        :aria-pressed="mode === 'helium'"
        @click="mode = 'helium'"
      >
        <span class="il-atom il-atom-helium" aria-hidden="true"><svg class="atom-svg" viewBox="0 0 24 24" focusable="false"><use href="#fb-helium"/></svg></span>
        <span class="il-tab-text">
          <span class="il-tab-name">Helium</span>
        </span>
      </button>
    </div>

    <Transition name="il-panel" mode="out-in">
      <section v-if="mode === 'neon'" key="neon" class="il-panel" aria-label="Neon 列表">
        <ul class="il-list">
          <li v-for="(id, idx) in ADBLOCK" :key="'neon-' + id" class="il-row" :style="{ '--i': idx }">
            <div class="il-row-head">
              <h3 class="il-name">{{ NEON[id].name }}</h3>
              <span v-if="meta(NEON[id])" class="il-meta">{{ meta(NEON[id]) }}</span>
            </div>
            <div class="il-row-body">
              <code class="il-url"><template v-for="(part, i) in urlParts(NEON[id].url)" :key="i">{{ part }}<wbr></template></code>
              <div class="il-actions">
                <button
                  type="button"
                  class="il-copy"
                  :class="{ done: copied === NEON[id].url }"
                  :aria-label="'复制 ' + NEON[id].name + ' 地址'"
                  @click="copy(NEON[id].url)"
                >{{ copied === NEON[id].url ? '已复制' : '复制' }}</button>
                <a class="il-add" :href="subscribeUrl(NEON[id])">添加到 AdGuard <span aria-hidden="true">↗</span></a>
              </div>
            </div>
          </li>
        </ul>
      </section>

      <section v-else key="helium" class="il-panel" aria-label="Helium 列表">
        <ul class="il-list">
          <li v-for="(id, idx) in ADBLOCK" :key="'helium-' + id" class="il-row" :style="{ '--i': idx }">
            <div class="il-row-head">
              <h3 class="il-name">{{ HELIUM[id].name }}</h3>
              <span v-if="meta(HELIUM[id])" class="il-meta">{{ meta(HELIUM[id]) }}</span>
            </div>
            <div class="il-row-body">
              <code class="il-url"><template v-for="(part, i) in urlParts(HELIUM[id].url)" :key="i">{{ part }}<wbr></template></code>
              <div class="il-actions">
                <button
                  type="button"
                  class="il-copy"
                  :class="{ done: copied === HELIUM[id].url }"
                  :aria-label="'复制 ' + HELIUM[id].name + ' 地址'"
                  @click="copy(HELIUM[id].url)"
                >{{ copied === HELIUM[id].url ? '已复制' : '复制' }}</button>
                <a class="il-add" :href="subscribeUrl(HELIUM[id])">添加到 AdGuard <span aria-hidden="true">↗</span></a>
              </div>
            </div>
          </li>
        </ul>
      </section>
    </Transition>

    <section class="il-script" aria-labelledby="script-title">
      <header class="il-script-head">
        <span class="il-atom il-atom-lithium" aria-hidden="true"><svg class="atom-svg" viewBox="0 0 24 24" focusable="false"><use href="#fb-lithium"/></svg></span>
        <h2 id="script-title" class="il-script-title">{{ SCRIPT.name }}</h2>
      </header>

      <div class="il-script-links">
        <div class="il-link-row">
          <code class="il-url"><template v-for="(part, i) in urlParts(SCRIPT.url)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === SCRIPT.url }"
            aria-label="复制脚本地址"
            @click="copy(SCRIPT.url)"
          >{{ copied === SCRIPT.url ? '已复制' : '复制' }}</button>
        </div>
        <div class="il-link-row">
          <code class="il-url"><template v-for="(part, i) in urlParts(SCRIPT.proxy)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === SCRIPT.proxy }"
            aria-label="复制脚本备用地址"
            @click="copy(SCRIPT.proxy)"
          >{{ copied === SCRIPT.proxy ? '已复制' : '复制' }}</button>
        </div>
      </div>

      <div class="il-script-actions">
        <a class="il-add" :href="SCRIPT.url">安装脚本 <span aria-hidden="true">↗</span></a>
      </div>
    </section>
  </div>
</template>

<style scoped>
.fb-install {
  margin: 22px 0 8px;
}

/* 版本切换 */
.il-tabs {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.il-tab {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 58px;
  padding: 10px 14px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
  color: inherit;
  text-align: left;
  cursor: pointer;
  transition: transform 200ms var(--ease-open), opacity 200ms var(--ease-open);
}

.il-tab[aria-pressed="true"] {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}

.il-tab:focus-visible,
.il-copy:focus-visible,
.il-add:focus-visible {
  outline: 2px solid var(--vp-c-brand-1);
  outline-offset: 2px;
}

.il-tab-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.il-tab-name {
  font-family: var(--vp-font-family-mono);
  font-size: 16px;
  font-weight: 700;
  line-height: 1.35;
  color: var(--vp-c-text-1);
}

/* 原子图标 */
.fb-atom-defs {
  position: absolute;
  width: 0;
  height: 0;
  overflow: hidden;
}

.il-atom {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  flex: none;
  color: var(--vp-c-text-2);
}

.atom-svg {
  display: block;
  width: 100%;
  height: 100%;
}

.il-atom-neon {
  color: var(--ctp-latte-peach);
}

.il-atom-helium {
  color: var(--ctp-latte-teal);
}

.il-atom-lithium {
  color: var(--ctp-latte-blue);
}

.dark .il-atom-neon {
  color: var(--ctp-mocha-peach);
}

.dark .il-atom-helium {
  color: var(--ctp-mocha-teal);
}

.dark .il-atom-lithium {
  color: var(--ctp-mocha-blue);
}

/* 列表 */
.il-panel {
  margin-top: 14px;
  overflow: hidden;
  border: 1px solid var(--vp-c-divider);
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
  transform-origin: 50% 0;
}

.il-panel-enter-active {
  transition: opacity 260ms var(--ease-open), transform 300ms var(--ease-open);
}

.il-panel-enter-from {
  opacity: 0;
  transform: translate3d(0, -0.85rem, 0) scale(0.985);
}

.il-panel-leave-active {
  transition: opacity 180ms var(--ease-close), transform 180ms var(--ease-close);
}

.il-panel-leave-to {
  opacity: 0;
  transform: translate3d(0, -1.5rem, 0) scale(0.92);
}

.il-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.il-row {
  margin: 0;
  padding: 15px 18px;
  animation: il-row-in 380ms var(--ease-open) both;
  animation-delay: calc(var(--i, 0) * 32ms);
}

.il-row + .il-row {
  border-top: 1px solid var(--vp-c-divider);
}


.il-row-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 9px;
}

.il-row-head .il-name {
  margin: 0;
  padding: 0;
  border: 0;
  font-family: var(--vp-font-family-base);
  font-size: 16px;
  font-weight: 700;
  line-height: 1.4;
  color: var(--vp-c-text-1);
}


.il-meta {
  flex: none;
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  line-height: 1.4;
  color: var(--vp-c-text-2);
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.il-row-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 8px 14px;
}

.il-url {
  display: block;
  min-width: 0;
  margin: 0;
  padding: 8px 11px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 9px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  line-height: 1.55;
  white-space: normal;
  overflow-wrap: anywhere;
  word-break: normal;
  user-select: all;
}

.il-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.il-copy {
  flex: none;
  min-width: 62px;
  height: 34px;
  padding: 0 12px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-size: 13px;
  font-weight: 600;
  line-height: 1;
  cursor: pointer;
  transition: transform 180ms var(--ease-open), opacity 180ms var(--ease-open);
}

.il-copy.done {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
  animation: il-copy-pop 280ms var(--ease-open);
}

.il-add {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  height: 34px;
  padding: 0 13px;
  border-radius: 8px;
  background: var(--vp-c-brand-1);
  color: #11111b;
  font-size: 13px;
  font-weight: 650;
  line-height: 1;
  text-decoration: none;
  white-space: nowrap;
  transition: transform 180ms var(--ease-open), opacity 180ms var(--ease-open);
}

@media (hover: hover) {
  .il-tab:hover {
    transform: translateY(-1px);
  }

  .il-copy:hover {
    border-color: var(--vp-c-text-3);
    color: var(--vp-c-text-1);
    transform: translateY(-1px);
  }

  .il-add:hover {
    background: var(--vp-c-brand-2);
    transform: translateY(-1px);
  }
}

.il-tab:active {
  transform: scale(0.985);
}

.il-copy:active,
.il-add:active {
  transform: scale(0.96);
}

/* 脚本 */
.il-script {
  margin-top: 24px;
  padding: 18px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
}

.il-script-head {
  display: flex;
  align-items: center;
  gap: 12px;
}

.il-script-title {
  margin: 0;
  padding: 0;
  border: 0;
  font-size: 18px;
  font-weight: 700;
  line-height: 1.4;
  color: var(--vp-c-text-1);
}

.il-script-links {
  margin-top: 14px;
  border-top: 1px solid var(--vp-c-divider);
}

.il-link-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  padding: 12px 0;
  border-bottom: 1px solid var(--vp-c-divider);
}

.il-script-actions {
  margin-top: 14px;
}

@keyframes il-row-in {
  from { opacity: 0; transform: translate3d(0, 8px, 0); }
  to { opacity: 1; transform: none; }
}

@keyframes il-copy-pop {
  0% { transform: scale(1); }
  45% { transform: scale(1.07); }
  100% { transform: scale(1); }
}

@media (max-width: 640px) {
  .fb-install {
    margin-top: 18px;
  }

  .il-tab {
    min-height: 56px;
    padding: 9px 11px;
    gap: 8px;
  }

  .il-row {
    padding: 13px 13px 13px 12px;
  }

  .il-script {
    padding: 14px;
  }

  .il-row-body {
    grid-template-columns: minmax(0, 1fr);
  }

  .il-actions {
    justify-content: flex-end;
  }

  .il-copy,
  .il-add {
    height: 38px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .il-row,
  .il-copy.done {
    animation: none;
  }

  .il-panel-enter-from,
  .il-panel-leave-to {
    transform: none;
  }
}
</style>
