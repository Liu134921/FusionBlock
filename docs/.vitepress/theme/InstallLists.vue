<script setup>
import { onMounted } from 'vue'
import { ADBLOCK, ITEMS, LITE, SCRIPT, subscribeUrl, useCopy, useLive } from './links'
import { current, mirrorUrl, pick, testing } from './mirrors'

const { meta } = useLive()
const { copied, copy } = useCopy()

/* 进页面先按你的网络测一轮，选中最快的那个线路；测完再把地址换过去 */
onMounted(() => pick())

function u(id, table = ITEMS) {
  return mirrorUrl(table[id].file)
}

function urlParts(url) {
  const parts = url.split('/')
  return parts.map((part, i) => i < parts.length - 1 ? part + '/' : part)
}
</script>

<template>
  <div class="il-wrap">
    <p class="il-mirror">
      <span class="il-mirror-dot" :class="{ live: !testing }" aria-hidden="true"></span>
      线路 <b>{{ current.name }}</b>
      <template v-if="current.ms"> · {{ current.ms }} ms</template>
      <template v-else> · 未测速</template>
      <button type="button" class="il-mirror-retest" :disabled="testing" @click="pick()">
        {{ testing ? '测速中…' : '重新测速' }}
      </button>
    </p>

    <section class="il" aria-label="Normal 四份">
      <header class="il-group">
        <span class="il-group-name">Normal</span>
        <span class="il-group-sub">全量</span>
      </header>

      <article
        v-for="id in ADBLOCK"
        :key="'n-' + id"
        class="il-item"
        :class="'il-' + id.toLowerCase()"
      >
        <header class="il-head">
          <span class="il-dot" aria-hidden="true"></span>
          <span class="il-name">{{ ITEMS[id].name }}</span>
          <span class="il-tag">{{ ITEMS[id].tag }}</span>
          <span v-if="meta(ITEMS[id])" class="il-meta">{{ meta(ITEMS[id]) }}</span>
        </header>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(u(id))" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === u(id) }"
            :aria-label="'复制 ' + ITEMS[id].name + ' 地址'"
            @click="copy(u(id))"
          >{{ copied === u(id) ? '已复制' : '复制' }}</button>
        </div>

        <a class="il-add" :href="subscribeUrl(ITEMS[id])">
          一键添加至 AdGuard <span aria-hidden="true">↗</span>
        </a>
      </article>
    </section>

    <section class="il il-lite-group" aria-label="Lite 四份">
      <header class="il-group">
        <span class="il-group-name">Lite</span>
        <span class="il-group-sub">精简版</span>
      </header>

      <article
        v-for="id in ADBLOCK"
        :key="'l-' + id"
        class="il-item il-lite"
        :class="'il-' + id.toLowerCase()"
      >
        <header class="il-head">
          <span class="il-dot" aria-hidden="true"></span>
          <span class="il-name">{{ LITE[id].name }}</span>
          <span class="il-tag">{{ LITE[id].tag }}</span>
          <span v-if="meta(LITE[id])" class="il-meta">{{ meta(LITE[id]) }}</span>
        </header>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(u(id, LITE))" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === u(id, LITE) }"
            :aria-label="'复制 ' + LITE[id].label + ' 地址'"
            @click="copy(u(id, LITE))"
          >{{ copied === u(id, LITE) ? '已复制' : '复制' }}</button>
        </div>

        <a class="il-add" :href="subscribeUrl(LITE[id])">
          一键添加至 AdGuard <span aria-hidden="true">↗</span>
        </a>
        <p class="il-note">{{ LITE[id].note }}</p>
      </article>
    </section>

    <section class="il" aria-label="增强脚本">
      <article class="il-item il-script">
        <header class="il-head">
          <span class="il-dot" aria-hidden="true"></span>
          <span class="il-name">{{ SCRIPT.name }}</span>
          <span class="il-tag">{{ SCRIPT.tag }}</span>
          <span class="il-meta">{{ SCRIPT.meta }}</span>
        </header>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(SCRIPT.url)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === SCRIPT.url }"
            :aria-label="'复制增强脚本地址'"
            @click="copy(SCRIPT.url)"
          >{{ copied === SCRIPT.url ? '已复制' : '复制' }}</button>
        </div>

        <div class="il-acts">
          <a class="il-add" :href="SCRIPT.url">安装 <span aria-hidden="true">↗</span></a>
        </div>
        <p class="il-note">装了油猴/Tampermonkey 点「安装」会直接弹安装页；AdGuard 客户端没有脚本协议，只能复制地址去「设置 → 扩展 → 添加」。</p>
      </article>
    </section>
  </div>
</template>

<style scoped>
.il-wrap {
  margin: 20px 0 8px;
}

.il-mirror {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin: 0 0 12px;
  font-size: 13px;
  color: var(--vp-c-text-2);
}

.il-mirror b {
  color: var(--vp-c-text-1);
  font-weight: 600;
}

.il-mirror-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--vp-c-text-3);
}

.il-mirror-dot.live {
  background: #40a02b;
}

.il-mirror-retest {
  margin-left: 4px;
  padding: 2px 8px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 6px;
  background: transparent;
  font-size: 12px;
  color: var(--vp-c-text-2);
  cursor: pointer;
}

.il-mirror-retest:hover:not(:disabled) {
  color: var(--vp-c-brand-1);
  border-color: var(--vp-c-brand-1);
}

.il-mirror-retest:disabled {
  opacity: 0.6;
  cursor: default;
}

.il {
  --il-code-bg: var(--vp-code-block-bg);
  --il-code-border: var(--vp-c-divider);
  margin: 0;
  overflow: hidden;
  border: 1px solid var(--vp-c-divider);
  border-radius: 14px;
  background: var(--vp-c-bg-soft);
}

.il + .il {
  margin-top: 16px;
}

.il-group {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 10px;
  padding: 11px 18px;
  border-bottom: 1px solid var(--vp-c-divider);
}

.il-group-name {
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--vp-c-text-1);
}

.il-group-sub {
  font-size: 12px;
  color: var(--vp-c-text-3);
}

.il-item {
  --il-accent: var(--vp-c-brand-1);
  --il-soft: var(--vp-c-brand-soft);
  padding: 15px 18px 13px;
  border-left: 3px solid var(--il-accent);
  background: linear-gradient(90deg, var(--il-soft), transparent 22%);
}

.il-item + .il-item {
  border-top: 1px solid var(--vp-c-divider);
}

.il-ads {
  --il-accent: var(--vp-c-brand-1);
  --il-soft: var(--vp-c-brand-soft);
}
.il-privacy {
  --il-accent: #179299;
  --il-soft: rgba(23, 146, 153, 0.1);
}
.il-phishing {
  --il-accent: #df8e1d;
  --il-soft: rgba(223, 142, 29, 0.1);
}
.il-annoyance {
  --il-accent: #8839ef;
  --il-soft: rgba(136, 57, 239, 0.09);
}
.il-tip {
  margin: 0 0 12px;
  padding: 0 2px;
  font-size: 13px;
  line-height: 1.7;
  color: var(--vp-c-text-2);
}
.il-script {
  --il-accent: #1e66f5;
  --il-soft: rgba(30, 102, 245, 0.08);
}
.dark .il-script {
  --il-accent: #89b4fa;
  --il-soft: rgba(137, 180, 250, 0.1);
}

.il-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.il-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--il-accent);
  box-shadow: 0 0 0 3px var(--il-soft);
}

.il-name {
  font-family: var(--vp-font-family-mono);
  font-size: 14px;
  font-weight: 700;
  letter-spacing: -0.01em;
  color: var(--vp-c-text-1);
}

.il-tag {
  padding: 1px 6px;
  border-radius: 999px;
  background: var(--il-soft);
  color: var(--il-accent);
  font-size: 10px;
  font-weight: 700;
}

.il-meta {
  margin-left: auto;
  font-family: var(--vp-font-family-mono);
  font-size: 10.5px;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}

.il-url {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 9px;
  padding: 5px 5px 5px 10px;
  border: 1px solid var(--il-code-border);
  border-radius: 9px;
  background: var(--il-code-bg);
}

.il .il-url-text {
  flex: 1;
  min-width: 0;
  padding: 0;
  background: transparent;
  color: var(--vp-c-text-2);
  font-family: var(--vp-font-family-mono);
  font-size: 10.5px;
  line-height: 1.5;
  overflow-wrap: break-word;
  user-select: all;
}

.il-copy {
  flex: none;
  min-width: 50px;
  height: 28px;
  padding: 0 9px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 7px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  font-size: 11px;
  font-weight: 650;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}

.il-copy:hover {
  border-color: var(--il-accent);
  color: var(--il-accent);
}

.il-copy.done {
  border-color: var(--il-accent);
  background: var(--il-soft);
  color: var(--il-accent);
}

.il-add {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  margin-top: 7px;
  color: var(--vp-c-text-3);
  font-size: 11px;
  font-weight: 500;
  text-decoration: none;
}

.il-acts { display: flex; flex-wrap: wrap; align-items: baseline; gap: 14px; }
.il-note { margin: 8px 0 0; font-size: 12.5px; line-height: 1.55; color: var(--vp-c-text-3); }
.il-add-plain {
  color: var(--vp-c-text-3);
}

.il-add:hover {
  color: var(--il-accent);
}

.dark .il {
  --il-code-bg: #202030;
  --il-code-border: rgba(205, 214, 244, 0.1);
  border-color: rgba(205, 214, 244, 0.1);
  background: #252536;
  box-shadow: 0 1px 0 rgba(255, 255, 255, 0.03) inset;
}

.dark .il-item + .il-item {
  border-top-color: rgba(205, 214, 244, 0.1);
}

.dark .il-privacy {
  --il-accent: #94e2d5;
  --il-soft: rgba(148, 226, 213, 0.1);
}
.dark .il-phishing {
  --il-accent: #f9e2af;
  --il-soft: rgba(249, 226, 175, 0.1);
}
.dark .il-annoyance {
  --il-accent: #cba6f7;
  --il-soft: rgba(203, 166, 247, 0.1);
}

.dark .il-copy {
  border-color: rgba(205, 214, 244, 0.14);
  background: #2a2a3c;
  color: #c7d0e6;
}

@media (max-width: 640px) {
  .il-wrap {
    margin-top: 16px;
  }
  .il-item {
    padding: 13px 13px 11px;
  }
  .il-name {
    font-size: 13px;
  }
  .il-meta {
    font-size: 10px;
  }
  .il .il-url-text {
    font-size: 10.5px;
    line-height: 1.45;
  }
  .il-copy {
    min-width: 48px;
    height: 30px;
    padding: 0 9px;
  }
  .il-add {
    min-height: 30px;
    margin-top: 3px;
    padding: 5px 0 2px;
    font-size: 11.5px;
  }
}
</style>
