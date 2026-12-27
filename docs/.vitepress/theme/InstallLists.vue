<script setup>
import { ADBLOCK, NEON, HELIUM, SCRIPT, subscribeUrl, useCopy, useLive } from './links'

const { meta } = useLive()
const { copied, copy } = useCopy()

function urlParts(url) {
  const parts = url.split('/')
  return parts.map((part, i) => i < parts.length - 1 ? part + '/' : part)
}
</script>

<template>
  <div class="il-wrap">
    <section class="il" aria-label="Neon 四份">
      <header class="il-group">
        <span class="il-group-name il-group-neon">
          <span class="il-atom il-atom-neon" aria-hidden="true">
            <span class="atom-scene">
              <span class="orbit-plane plane-a">
                <span class="orbit orbit-a">
                  <span class="electron e-top"></span>
                  <span class="electron e-right"></span>
                  <span class="electron e-bottom"></span>
                  <span class="electron e-left"></span>
                </span>
              </span>
              <span class="orbit-plane plane-b">
                <span class="orbit orbit-b">
                  <span class="electron e-top"></span>
                  <span class="electron e-right"></span>
                  <span class="electron e-bottom"></span>
                  <span class="electron e-left"></span>
                </span>
              </span>
              <span class="orbit-plane plane-inner">
                <span class="orbit orbit-inner">
                  <span class="electron e-left"></span>
                  <span class="electron e-right"></span>
                </span>
              </span>
                            <span class="atom-nucleus nucleus-neon">
                <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
              </span>
            </span>
          </span>
          Neon
        </span>
        <span class="il-group-sub">完整版</span>
      </header>

      <article
        v-for="id in ADBLOCK"
        :key="'n-' + id"
        class="il-item"
        :class="'il-' + id.toLowerCase()"
      >
        <header class="il-head">
          <span class="il-dot" aria-hidden="true"></span>
          <span class="il-name">{{ NEON[id].name }}</span>
          <span class="il-tag">{{ NEON[id].tag }}</span>
          <span v-if="meta(NEON[id])" class="il-meta">{{ meta(NEON[id]) }}</span>
        </header>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(NEON[id].url)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === NEON[id].url }"
            :aria-label="'复制 ' + NEON[id].name + ' 地址'"
            @click="copy(NEON[id].url)"
          >{{ copied === NEON[id].url ? '已复制' : '复制' }}</button>
        </div>

        <a class="il-add" :href="subscribeUrl(NEON[id])">
          一键添加至 AdGuard <span aria-hidden="true">↗</span>
        </a>
      </article>
    </section>

    <section class="il il-helium-group" aria-label="Helium 四份">
      <header class="il-group">
        <span class="il-group-name il-group-helium">
          <span class="il-atom il-atom-helium" aria-hidden="true">
            <span class="atom-scene">
              <span class="orbit-plane plane-he">
                <span class="orbit orbit-he">
                  <span class="electron e-left"></span>
                  <span class="electron e-right"></span>
                </span>
              </span>
                            <span class="atom-nucleus nucleus-helium">
                <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
                <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
              </span>
            </span>
          </span>
          Helium
        </span>
        <span class="il-group-sub">轻量稳定</span>
      </header>

      <article
        v-for="id in ADBLOCK"
        :key="'l-' + id"
        class="il-item il-helium"
        :class="'il-' + id.toLowerCase()"
      >
        <header class="il-head">
          <span class="il-dot" aria-hidden="true"></span>
          <span class="il-name">{{ HELIUM[id].name }}</span>
          <span class="il-tag">{{ HELIUM[id].tag }}</span>
          <span v-if="meta(HELIUM[id])" class="il-meta">{{ meta(HELIUM[id]) }}</span>
        </header>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(HELIUM[id].url)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === HELIUM[id].url }"
            :aria-label="'复制 ' + HELIUM[id].label + ' 地址'"
            @click="copy(HELIUM[id].url)"
          >{{ copied === HELIUM[id].url ? '已复制' : '复制' }}</button>
        </div>

        <a class="il-add" :href="subscribeUrl(HELIUM[id])">
          一键添加至 AdGuard <span aria-hidden="true">↗</span>
        </a>
        <p class="il-note">{{ HELIUM[id].note }}</p>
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

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(SCRIPT.proxy)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === SCRIPT.proxy }"
            :aria-label="'复制增强脚本代理地址'"
            @click="copy(SCRIPT.proxy)"
          >{{ copied === SCRIPT.proxy ? '已复制' : '复制' }}</button>
        </div>

        <div class="il-acts">
          <a class="il-add" :href="SCRIPT.url">安装 <span aria-hidden="true">↗</span></a>
        </div>
        <p class="il-note">站点打不开时用上面那条代理地址，走的是订阅同一条线路。装 Tampermonkey 后点「安装」会直接弹安装页；AdGuard 客户端没有脚本协议，只能复制地址去「设置 → 扩展 → 添加」。</p>
      </article>
    </section>
  </div>
</template>

<style scoped>
.il-wrap {
  margin: 20px 0 8px;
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
  align-items: center;
  gap: 10px;
  padding: 11px 18px;
  border-bottom: 1px solid var(--vp-c-divider);
}

.il-group-name {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--vp-font-family-mono);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: var(--vp-c-text-1);
}

.il-group-neon .il-atom { color: var(--ctp-latte-yellow); }
.il-group-helium .il-atom { color: var(--ctp-latte-teal); }
.dark .il-group-neon .il-atom { color: var(--ctp-mocha-yellow); }
.dark .il-group-helium .il-atom { color: var(--ctp-mocha-teal); }

.il-atom {
  position: relative;
  display: inline-block;
  width: 36px;
  height: 36px;
  flex: none;
  perspective: 150px;
}

.il-atom::before {
  content: '';
  position: absolute;
  inset: 5px;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.10;
  filter: blur(7px);
  animation: atom-glow 3.2s ease-in-out infinite;
}

.atom-scene {
  position: absolute;
  inset: 0;
  transform-style: preserve-3d;
  animation: atom-float 6s ease-in-out infinite;
}

.orbit-plane {
  position: absolute;
  inset: 0;
  transform-style: preserve-3d;
}

.plane-a { transform: rotateZ(20deg) rotateX(62deg); }
.plane-b { transform: rotateZ(-30deg) rotateY(62deg); }
.plane-inner { transform: rotateZ(35deg) rotateX(58deg) rotateY(25deg); }
.plane-he { transform: rotateZ(-22deg) rotateX(62deg); }

.orbit {
  position: absolute;
  inset: 2.5px;
  border-radius: 50%;
  transform-style: preserve-3d;
  animation: atom-orbit 2.2s linear infinite;
}

.orbit::before {
  content: '';
  position: absolute;
  inset: 0;
  border: 1.4px solid currentColor;
  border-radius: 50%;
  opacity: 0.62;
}

.orbit-b { animation-duration: 2.8s; animation-direction: reverse; }
.orbit-b::before { opacity: 0.42; }
.orbit-inner { inset: 9px; animation-duration: 1.5s; animation-direction: reverse; }
.orbit-inner::before { border-width: 1.2px; opacity: 0.78; }
.orbit-he { animation-duration: 2s; }
.orbit-he::before { opacity: 0.72; }

.electron {
  --dot: 4.4px;
  position: absolute;
  width: var(--dot);
  height: var(--dot);
  border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #fff 0 14%, currentColor 58%);
  box-shadow: 0 0 5px currentColor;
}

.orbit-inner .electron { --dot: 3.2px; }
.e-top { top: 0; left: 50%; transform: translate(-50%, -50%); }
.e-right { top: 50%; left: 100%; transform: translate(-50%, -50%); }
.e-bottom { top: 100%; left: 50%; transform: translate(-50%, -50%); }
.e-left { top: 50%; left: 0; transform: translate(-50%, -50%); }

.atom-nucleus {
  position: absolute;
  top: 50%;
  left: 50%;
  z-index: 2;
  animation: atom-pulse 2.4s ease-in-out infinite;
}

.nucleus-neon {
  width: 14px;
  height: 14px;
  margin: -7px 0 0 -7px;
}

.nucleus-helium {
  width: 11px;
  height: 11px;
  margin: -5.5px 0 0 -5.5px;
}

.nucleon {
  position: absolute;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: inset -1px -1px 1.5px rgba(0, 0, 0, 0.35), 0 0 2px rgba(0, 0, 0, 0.18);
}

.nucleon.proton {
  background: radial-gradient(circle at 32% 28%, #ffc2c7 0 10%, #e64553 48%, #a32035 100%);
}

.nucleon.neutron {
  background: radial-gradient(circle at 32% 28%, #d6dcff 0 10%, #7287fd 48%, #4b5dca 100%);
}

.quark {
  position: absolute;
  width: 1.25px;
  height: 1.25px;
  border-radius: 50%;
  box-shadow: 0 0 1px rgba(255, 255, 255, 0.85);
}

.quark:nth-child(1) { top: 9%; left: 50%; transform: translateX(-50%); background: #f38ba8; }
.quark:nth-child(2) { bottom: 12%; left: 11%; background: #a6e3a1; }
.quark:nth-child(3) { right: 11%; bottom: 12%; background: #89b4fa; }

/* 氦核（示为 2p + 2n） */
.nucleus-helium .nucleon:nth-child(1) { top: 3px; left: 0.5px; }
.nucleus-helium .nucleon:nth-child(2) { top: 0.5px; left: 3px; }
.nucleus-helium .nucleon:nth-child(3) { top: 5.5px; left: 3px; }
.nucleus-helium .nucleon:nth-child(4) { top: 3px; left: 5.5px; }

/* 氖核（中心 + 六角核子簇；4p + 3n 示意） */
.nucleus-neon .nucleon:nth-child(1) { top: 4.5px; left: 4.5px; }
.nucleus-neon .nucleon:nth-child(2) { top: 0; left: 4.5px; }
.nucleus-neon .nucleon:nth-child(3) { top: 2.2px; left: 8.5px; }
.nucleus-neon .nucleon:nth-child(4) { top: 6.8px; left: 8.5px; }
.nucleus-neon .nucleon:nth-child(5) { top: 9px; left: 4.5px; }
.nucleus-neon .nucleon:nth-child(6) { top: 6.8px; left: 0.5px; }
.nucleus-neon .nucleon:nth-child(7) { top: 2.2px; left: 0.5px; }

@keyframes atom-orbit {
  to { transform: rotateZ(360deg); }
}

@keyframes atom-float {
  0%, 100% { transform: rotateX(-8deg) rotateY(-10deg); }
  50% { transform: rotateX(8deg) rotateY(10deg); }
}

@keyframes atom-pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.08); }
}

@keyframes atom-glow {
  0%, 100% { opacity: 0.12; transform: scale(0.9); }
  50% { opacity: 0.22; transform: scale(1.12); }
}

@media (prefers-reduced-motion: reduce) {
  .il-atom::before,
  .atom-scene,
  .orbit,
  .atom-nucleus { animation: none; }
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

.dark .il-privacy {
  --il-accent: var(--ctp-mocha-teal);
  --il-soft: hsla(189, 71%, 73%, 0.12);
}
.dark .il-phishing {
  --il-accent: var(--ctp-mocha-yellow);
  --il-soft: hsla(41, 86%, 83%, 0.12);
}
.dark .il-annoyance {
  --il-accent: var(--ctp-mocha-mauve);
  --il-soft: hsla(267, 84%, 81%, 0.12);
}

.dark .il-script {
  --il-accent: var(--ctp-mocha-blue);
  --il-soft: hsla(217, 92%, 76%, 0.12);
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
