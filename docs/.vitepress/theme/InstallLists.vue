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
        <rect x="12.8" y="4.2" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
        <rect x="4.2" y="12.8" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
        <rect x="12.8" y="12.8" width="6.8" height="6.8" rx="1.7" fill="currentColor"/>
      </symbol>
      <symbol id="fb-helium" viewBox="0 0 24 24">
        <g fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" transform="translate(12.2 11.7) scale(.96) translate(-11.15 -13.5)">
          <path d="M12.7 19a2 2 0 0 0 1.4-.6l6.2-6.2a6 6 0 0 0-8.5-8.5L5.6 9.9A2 2 0 0 0 5 11.3V18a1 1 0 0 0 1 1z"/>
          <path d="M16 8 2 22"/>
          <path d="M17.5 15H9"/>
        </g>
      </symbol>
      <symbol id="fb-lithium" viewBox="0 0 24 24">
        <g fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
          <rect x="2.8" y="6.3" width="16.2" height="11.4" rx="2.6"/>
          <path d="M19 9.8h1.2a1.1 1.1 0 0 1 1.1 1.1v2.2a1.1 1.1 0 0 1-1.1 1.1H19"/>
          <path d="M7 10.4v3.2M10.5 10.4v3.2M14 10.4v3.2"/>
        </g>
      </symbol>
    </svg>
    <div class="il-tabs" role="group" aria-label="选择列表版本">
      <button
        type="button"
        class="il-tab il-tab-neon"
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
        class="il-tab il-tab-helium"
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
      <section v-if="mode === 'neon'" key="neon" class="il-panel il-panel-neon" aria-label="Neon 列表">
        <ul class="il-list">
          <li v-for="(id, idx) in ADBLOCK" :key="'neon-' + id" class="il-row" :class="'il-' + id.toLowerCase()" :style="{ '--i': idx }">
            <div class="il-row-head">
              <h3 class="il-name">{{ NEON[id].name }}</h3>
              <span v-if="meta(NEON[id])" class="il-meta">{{ meta(NEON[id]) }}</span>
            </div>
            <div class="il-row-body">
              <div class="il-url-box">
                <code class="il-url"><template v-for="(part, i) in urlParts(NEON[id].url)" :key="i">{{ part }}<wbr></template></code>
  <button
                    type="button"
                    class="il-copy"
                    :class="{ done: copied === NEON[id].url }"
                    :aria-label="'复制 ' + NEON[id].name + ' 地址'"
                    @click="copy(NEON[id].url)"
                  >{{ copied === NEON[id].url ? '已复制' : '复制' }}</button>
              </div>
  <a class="il-add" :href="subscribeUrl(NEON[id])">添加到 AdGuard <span aria-hidden="true">↗</span></a>
            </div>
          </li>
        </ul>
      </section>

      <section v-else key="helium" class="il-panel il-panel-helium" aria-label="Helium 列表">
        <ul class="il-list">
          <li v-for="(id, idx) in ADBLOCK" :key="'helium-' + id" class="il-row" :class="'il-' + id.toLowerCase()" :style="{ '--i': idx }">
            <div class="il-row-head">
              <h3 class="il-name">{{ HELIUM[id].name }}</h3>
              <span v-if="meta(HELIUM[id])" class="il-meta">{{ meta(HELIUM[id]) }}</span>
            </div>
            <div class="il-row-body">
              <div class="il-url-box">
                <code class="il-url"><template v-for="(part, i) in urlParts(HELIUM[id].url)" :key="i">{{ part }}<wbr></template></code>
  <button
                    type="button"
                    class="il-copy"
                    :class="{ done: copied === HELIUM[id].url }"
                    :aria-label="'复制 ' + HELIUM[id].name + ' 地址'"
                    @click="copy(HELIUM[id].url)"
                  >{{ copied === HELIUM[id].url ? '已复制' : '复制' }}</button>
              </div>
  <a class="il-add" :href="subscribeUrl(HELIUM[id])">添加到 AdGuard <span aria-hidden="true">↗</span></a>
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
  --il-tab-accent: var(--vp-c-brand-1);
  --il-tab-soft: var(--vp-c-brand-soft);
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
  transition: transform 200ms var(--ease-open), opacity 200ms var(--ease-open), border-color 150ms var(--ease-open), background-color 150ms var(--ease-open);
}

.il-tab-neon {
  --il-tab-accent: var(--ctp-latte-blue);
  --il-tab-soft: rgba(30, 102, 245, 0.12);
}

.il-tab-helium {
  --il-tab-accent: var(--ctp-latte-teal);
  --il-tab-soft: rgba(23, 146, 153, 0.12);
}

.dark .il-tab-neon {
  --il-tab-accent: var(--ctp-mocha-blue);
  --il-tab-soft: rgba(137, 180, 250, 0.16);
}

.dark .il-tab-helium {
  --il-tab-accent: var(--ctp-mocha-teal);
  --il-tab-soft: rgba(148, 226, 213, 0.16);
}

.il-tab[aria-pressed="true"] {
  border-color: var(--il-tab-accent);
  background: var(--il-tab-soft);
}

.il-tab[aria-pressed="true"] .il-tab-name {
  color: var(--il-tab-accent);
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
  color: var(--ctp-latte-blue);
}

.il-atom-helium {
  color: var(--ctp-latte-teal);
}

.il-atom-lithium {
  color: var(--ctp-latte-blue);
}

.dark .il-atom-neon {
  color: var(--ctp-mocha-blue);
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

.il-panel-neon .il-row.il-ads {
  --il-dot: var(--ctp-latte-red);
  --il-dot-soft: rgba(210, 15, 57, 0.22);
}

.il-panel-neon .il-row.il-privacy {
  --il-dot: var(--ctp-latte-peach);
  --il-dot-soft: rgba(254, 100, 11, 0.22);
}

.il-panel-neon .il-row.il-phishing {
  --il-dot: var(--ctp-latte-yellow);
  --il-dot-soft: rgba(223, 142, 29, 0.24);
}

.il-panel-neon .il-row.il-malware {
  --il-dot: var(--ctp-latte-pink);
  --il-dot-soft: rgba(234, 118, 203, 0.22);
}

.il-panel-neon .il-row.il-annoyance {
  --il-dot: var(--ctp-latte-mauve);
  --il-dot-soft: rgba(136, 57, 239, 0.22);
}

.il-panel-helium .il-row.il-ads {
  --il-dot: var(--ctp-latte-blue);
  --il-dot-soft: rgba(30, 102, 245, 0.22);
}

.il-panel-helium .il-row.il-privacy {
  --il-dot: var(--ctp-latte-sky);
  --il-dot-soft: rgba(4, 165, 229, 0.22);
}

.il-panel-helium .il-row.il-phishing {
  --il-dot: var(--ctp-latte-teal);
  --il-dot-soft: rgba(23, 146, 153, 0.22);
}

.il-panel-helium .il-row.il-malware {
  --il-dot: var(--ctp-latte-green);
  --il-dot-soft: rgba(64, 160, 43, 0.22);
}

.il-panel-helium .il-row.il-annoyance {
  --il-dot: var(--ctp-latte-lavender);
  --il-dot-soft: rgba(114, 135, 253, 0.22);
}

.dark .il-panel-neon .il-row.il-ads {
  --il-dot: var(--ctp-mocha-red);
  --il-dot-soft: rgba(243, 139, 168, 0.24);
}

.dark .il-panel-neon .il-row.il-privacy {
  --il-dot: var(--ctp-mocha-peach);
  --il-dot-soft: rgba(250, 179, 135, 0.24);
}

.dark .il-panel-neon .il-row.il-phishing {
  --il-dot: var(--ctp-mocha-yellow);
  --il-dot-soft: rgba(249, 226, 175, 0.24);
}

.dark .il-panel-neon .il-row.il-malware {
  --il-dot: var(--ctp-mocha-pink);
  --il-dot-soft: rgba(245, 194, 231, 0.24);
}

.dark .il-panel-neon .il-row.il-annoyance {
  --il-dot: var(--ctp-mocha-mauve);
  --il-dot-soft: rgba(203, 166, 247, 0.24);
}

.dark .il-panel-helium .il-row.il-ads {
  --il-dot: var(--ctp-mocha-blue);
  --il-dot-soft: rgba(137, 180, 250, 0.24);
}

.dark .il-panel-helium .il-row.il-privacy {
  --il-dot: var(--ctp-mocha-sky);
  --il-dot-soft: rgba(137, 220, 235, 0.24);
}

.dark .il-panel-helium .il-row.il-phishing {
  --il-dot: var(--ctp-mocha-teal);
  --il-dot-soft: rgba(148, 226, 213, 0.24);
}

.dark .il-panel-helium .il-row.il-malware {
  --il-dot: var(--ctp-mocha-green);
  --il-dot-soft: rgba(166, 227, 161, 0.24);
}

.dark .il-panel-helium .il-row.il-annoyance {
  --il-dot: var(--ctp-mocha-lavender);
  --il-dot-soft: rgba(180, 190, 254, 0.24);
}

.il-row-head .il-name {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  margin: 0;
  padding: 0;
  border: 0;
  font-family: var(--vp-font-family-base);
  font-size: 16px;
  font-weight: 700;
  line-height: 1.4;
  color: var(--vp-c-text-1);
}


.il-row-head .il-name::before {
  content: '';
  width: 8px;
  height: 8px;
  flex: none;
  border-radius: 50%;
  background: var(--il-dot);
  box-shadow: 0 0 0 3px var(--il-dot-soft), 0 0 12px 2px var(--il-dot-soft);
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
  display: flex;
  flex-direction: column;
  align-items: stretch;
}

.il-url-box {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  padding: 5px 5px 5px 11px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 9px;
  background: var(--vp-c-bg);
}

.il-url {
  flex: 1;
  display: block;
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: var(--vp-c-text-2);
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  line-height: 1.55;
  white-space: normal;
  overflow-wrap: anywhere;
  word-break: normal;
  user-select: all;
}

.il-copy {
  flex: none;
  min-width: 54px;
  height: 30px;
  padding: 0 10px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 7px;
  background: var(--vp-c-bg-soft);
  color: var(--vp-c-text-2);
  font-size: 12px;
  font-weight: 650;
  line-height: 1;
  cursor: pointer;
  transition: border-color 150ms var(--ease-open), color 150ms var(--ease-open), transform 180ms var(--ease-open);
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
  align-self: flex-start;
  gap: 3px;
  margin-top: 8px;
  color: var(--vp-c-text-2);
  font-size: 12.5px;
  font-weight: 600;
  line-height: 1.4;
  text-decoration: none;
  white-space: nowrap;
  transition: color 150ms var(--ease-open);
}

@media (hover: hover) {
  .il-tab:hover {
    transform: translateY(-1px);
  }

  .il-copy:hover {
    border-color: var(--vp-c-text-3);
    color: var(--vp-c-text-1);
  }

  .il-add:hover {
    color: var(--vp-c-brand-1);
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
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid var(--vp-c-divider);
}

.il-link-row {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  padding: 5px 5px 5px 11px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 9px;
  background: var(--vp-c-bg);
}

.il-script-actions {
  margin-top: 9px;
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

  .il-copy {
    height: 32px;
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
