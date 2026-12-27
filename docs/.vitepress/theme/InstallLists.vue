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
            <span class="orbit-ring ring-a"></span>
            <span class="orbit-ring ring-b"></span>
            <span class="orbit-ring ring-inner"></span>
            <span class="atom-electrons">
              <span class="electron electron-a v1"></span>
              <span class="electron electron-a v2"></span>
              <span class="electron electron-a v3"></span>
              <span class="electron electron-a v4"></span>
              <span class="electron electron-b v1"></span>
              <span class="electron electron-b v2"></span>
              <span class="electron electron-b v3"></span>
              <span class="electron electron-b v4"></span>
              <span class="electron electron-inner v1"></span>
              <span class="electron electron-inner v2"></span>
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
          Neon
        </span><span class="il-group-sub">完整版</span>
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
            <span class="orbit-ring ring-he"></span>
            <span class="atom-electrons">
              <span class="electron electron-he v1"></span>
              <span class="electron electron-he v2"></span>
            </span>
            <span class="atom-nucleus nucleus-helium">
              <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
              <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
              <span class="nucleon neutron"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
              <span class="nucleon proton"><i class="quark"></i><i class="quark"></i><i class="quark"></i></span>
            </span>
          </span>
          Helium
        </span><span class="il-group-sub">轻量稳定</span>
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
  animation: atom-float 7s ease-in-out infinite;
}

.il-atom::before {
  content: '';
  position: absolute;
  inset: 14px;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.07;
  filter: blur(4px);
  animation: atom-glow 3.2s ease-in-out infinite;
}

.orbit-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  border: 1.3px solid currentColor;
  border-radius: 50%;
  opacity: 0.58;
}

.ring-a {
  width: 31px;
  height: 14.5px;
  margin: -7.25px 0 0 -15.5px;
  transform: rotate(20deg);
}

.ring-b {
  width: 31px;
  height: 14.5px;
  margin: -7.25px 0 0 -15.5px;
  transform: rotate(-65deg);
  opacity: 0.42;
}

.ring-inner {
  width: 18px;
  height: 9.5px;
  margin: -4.75px 0 0 -9px;
  transform: rotate(55deg);
  border-width: 1.2px;
  opacity: 0.72;
}

.ring-he {
  width: 31px;
  height: 14.5px;
  margin: -7.25px 0 0 -15.5px;
  transform: rotate(-22deg);
  opacity: 0.74;
}

.atom-electrons {
  position: absolute;
  inset: 0;
}

.electron {
  --dot: 4px;
  position: absolute;
  top: 50%;
  left: 50%;
  width: var(--dot);
  height: var(--dot);
  border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #fff 0 14%, currentColor 58%);
  box-shadow: 0 0 5px currentColor, 0 0 10px currentColor;
  will-change: transform;
}

.electron-inner { --dot: 2.8px; }

.electron-a.v1 { animation: electron-a 0.78s linear -0.08s infinite; }
.electron-a.v2 { animation: electron-a 0.94s linear -0.47s infinite; }
.electron-a.v3 { animation: electron-a 0.85s linear -0.71s infinite; }
.electron-a.v4 { animation: electron-a 1.05s linear -0.26s infinite; }

.electron-b.v1 { animation: electron-b 0.96s linear -0.33s infinite; }
.electron-b.v2 { animation: electron-b 0.82s linear -0.62s infinite; }
.electron-b.v3 { animation: electron-b 1.08s linear -0.15s infinite; }
.electron-b.v4 { animation: electron-b 0.88s linear -0.81s infinite; }

.electron-inner.v1 { animation: electron-inner 0.58s linear -0.12s infinite; }
.electron-inner.v2 { animation: electron-inner 0.66s linear -0.44s infinite; }

.electron-he.v1 { animation: electron-he 0.82s linear -0.17s infinite; }
.electron-he.v2 { animation: electron-he 0.94s linear -0.56s infinite; }

.atom-nucleus {
  position: absolute;
  top: 50%;
  left: 50%;
  z-index: 2;
  animation: atom-pulse 2.4s ease-in-out infinite;
}

.nucleus-neon {
  width: 3.4px;
  height: 3.4px;
  margin: -1.7px 0 0 -1.7px;
}

.nucleus-helium {
  width: 2.4px;
  height: 2.4px;
  margin: -1.2px 0 0 -1.2px;
}

.nucleon {
  position: absolute;
  width: 1.28px;
  height: 1.28px;
  border-radius: 50%;
  overflow: hidden;
  box-shadow: inset -0.25px -0.25px 0.3px rgba(0, 0, 0, 0.3);
}

.nucleus-helium .nucleon {
  width: 1.02px;
  height: 1.02px;
}

.nucleon.proton {
  background: radial-gradient(circle at 32% 28%, #ffc2c7 0 10%, #e64553 48%, #a32035 100%);
}

.nucleon.neutron {
  background: radial-gradient(circle at 32% 28%, #d6dcff 0 10%, #7287fd 48%, #4b5dca 100%);
}

.quark {
  position: absolute;
  width: 0.34px;
  height: 0.34px;
  border-radius: 50%;
}

.quark:nth-child(1) { top: 5%; left: 50%; transform: translateX(-50%); background: #f38ba8; }
.quark:nth-child(2) { bottom: 8%; left: 8%; background: #a6e3a1; }
.quark:nth-child(3) { right: 8%; bottom: 8%; background: #89b4fa; }

/* 氦核（2p + 2n） */
.nucleus-helium .nucleon:nth-child(1) { top: 0.69px; left: 0.14px; }
.nucleus-helium .nucleon:nth-child(2) { top: 0.14px; left: 0.69px; }
.nucleus-helium .nucleon:nth-child(3) { top: 1.24px; left: 0.69px; }
.nucleus-helium .nucleon:nth-child(4) { top: 0.69px; left: 1.24px; }

/* 氖核（中心 + 六角核子簇，4p + 3n 示意） */
.nucleus-neon .nucleon:nth-child(1) { top: 1.06px; left: 1.06px; }
.nucleus-neon .nucleon:nth-child(2) { top: 0.11px; left: 1.06px; }
.nucleus-neon .nucleon:nth-child(3) { top: 0.585px; left: 1.883px; }
.nucleus-neon .nucleon:nth-child(4) { top: 1.535px; left: 1.883px; }
.nucleus-neon .nucleon:nth-child(5) { top: 2.01px; left: 1.06px; }
.nucleus-neon .nucleon:nth-child(6) { top: 1.535px; left: 0.237px; }
.nucleus-neon .nucleon:nth-child(7) { top: 0.585px; left: 0.237px; }

@keyframes atom-float {
  0%, 100% { transform: translateY(-1px) rotate(-2deg); }
  50% { transform: translateY(1px) rotate(2deg); }
}

@keyframes atom-pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.04); }
}

@keyframes atom-glow {
  0%, 100% { opacity: 0.05; transform: scale(0.94); }
  50% { opacity: 0.10; transform: scale(1.06); }
}

@keyframes electron-a {
  0% { transform: translate(-50%, -50%) translate(14.57px, 5.30px) scale(1.000); opacity: 0.91; }
  4.1667% { transform: translate(-50%, -50%) translate(13.43px, 6.88px) scale(1.036); opacity: 0.93; }
  8.3333% { transform: translate(-50%, -50%) translate(11.37px, 8.00px) scale(1.070); opacity: 0.95; }
  12.5000% { transform: translate(-50%, -50%) translate(8.55px, 8.57px) scale(1.099); opacity: 0.97; }
  16.6667% { transform: translate(-50%, -50%) translate(5.14px, 8.55px) scale(1.121); opacity: 0.99; }
  20.8333% { transform: translate(-50%, -50%) translate(1.37px, 7.95px) scale(1.135); opacity: 1.00; }
  25.0000% { transform: translate(-50%, -50%) translate(-2.48px, 6.81px) scale(1.140); opacity: 1.00; }
  29.1667% { transform: translate(-50%, -50%) translate(-6.16px, 5.21px) scale(1.135); opacity: 1.00; }
  33.3333% { transform: translate(-50%, -50%) translate(-9.43px, 3.25px) scale(1.121); opacity: 0.99; }
  37.5000% { transform: translate(-50%, -50%) translate(-12.05px, 1.07px) scale(1.099); opacity: 0.97; }
  41.6667% { transform: translate(-50%, -50%) translate(-13.85px, -1.18px) scale(1.070); opacity: 0.95; }
  45.8333% { transform: translate(-50%, -50%) translate(-14.71px, -3.36px) scale(1.036); opacity: 0.93; }
  50.0000% { transform: translate(-50%, -50%) translate(-14.57px, -5.30px) scale(1.000); opacity: 0.91; }
  54.1667% { transform: translate(-50%, -50%) translate(-13.43px, -6.88px) scale(0.964); opacity: 0.89; }
  58.3333% { transform: translate(-50%, -50%) translate(-11.37px, -8.00px) scale(0.930); opacity: 0.86; }
  62.5000% { transform: translate(-50%, -50%) translate(-8.55px, -8.57px) scale(0.901); opacity: 0.85; }
  66.6667% { transform: translate(-50%, -50%) translate(-5.14px, -8.55px) scale(0.879); opacity: 0.83; }
  70.8333% { transform: translate(-50%, -50%) translate(-1.37px, -7.95px) scale(0.865); opacity: 0.82; }
  75.0000% { transform: translate(-50%, -50%) translate(2.48px, -6.81px) scale(0.860); opacity: 0.82; }
  79.1667% { transform: translate(-50%, -50%) translate(6.16px, -5.21px) scale(0.865); opacity: 0.82; }
  83.3333% { transform: translate(-50%, -50%) translate(9.43px, -3.25px) scale(0.879); opacity: 0.83; }
  87.5000% { transform: translate(-50%, -50%) translate(12.05px, -1.07px) scale(0.901); opacity: 0.85; }
  91.6667% { transform: translate(-50%, -50%) translate(13.85px, 1.18px) scale(0.930); opacity: 0.86; }
  95.8333% { transform: translate(-50%, -50%) translate(14.71px, 3.36px) scale(0.964); opacity: 0.89; }
  100% { transform: translate(-50%, -50%) translate(14.57px, 5.30px) scale(1.000); opacity: 0.91; }
}

@keyframes electron-b {
  0% { transform: translate(-50%, -50%) translate(6.55px, -14.05px) scale(1.000); opacity: 0.91; }
  4.1667% { transform: translate(-50%, -50%) translate(8.03px, -12.78px) scale(1.036); opacity: 0.93; }
  8.3333% { transform: translate(-50%, -50%) translate(8.96px, -10.63px) scale(1.070); opacity: 0.95; }
  12.5000% { transform: translate(-50%, -50%) translate(9.28px, -7.77px) scale(1.099); opacity: 0.97; }
  16.6667% { transform: translate(-50%, -50%) translate(8.97px, -4.37px) scale(1.121); opacity: 0.99; }
  20.8333% { transform: translate(-50%, -50%) translate(8.04px, -0.68px) scale(1.135); opacity: 1.00; }
  25.0000% { transform: translate(-50%, -50%) translate(6.57px, 3.06px) scale(1.140); opacity: 1.00; }
  29.1667% { transform: translate(-50%, -50%) translate(4.65px, 6.60px) scale(1.135); opacity: 1.00; }
  33.3333% { transform: translate(-50%, -50%) translate(2.42px, 9.68px) scale(1.121); opacity: 0.99; }
  37.5000% { transform: translate(-50%, -50%) translate(0.01px, 12.10px) scale(1.099); opacity: 0.97; }
  41.6667% { transform: translate(-50%, -50%) translate(-2.39px, 13.70px) scale(1.070); opacity: 0.95; }
  45.8333% { transform: translate(-50%, -50%) translate(-4.63px, 14.36px) scale(1.036); opacity: 0.93; }
  50.0000% { transform: translate(-50%, -50%) translate(-6.55px, 14.05px) scale(1.000); opacity: 0.91; }
  54.1667% { transform: translate(-50%, -50%) translate(-8.03px, 12.78px) scale(0.964); opacity: 0.89; }
  58.3333% { transform: translate(-50%, -50%) translate(-8.96px, 10.63px) scale(0.930); opacity: 0.86; }
  62.5000% { transform: translate(-50%, -50%) translate(-9.28px, 7.77px) scale(0.901); opacity: 0.85; }
  66.6667% { transform: translate(-50%, -50%) translate(-8.97px, 4.37px) scale(0.879); opacity: 0.83; }
  70.8333% { transform: translate(-50%, -50%) translate(-8.04px, 0.68px) scale(0.865); opacity: 0.82; }
  75.0000% { transform: translate(-50%, -50%) translate(-6.57px, -3.06px) scale(0.860); opacity: 0.82; }
  79.1667% { transform: translate(-50%, -50%) translate(-4.65px, -6.60px) scale(0.865); opacity: 0.82; }
  83.3333% { transform: translate(-50%, -50%) translate(-2.42px, -9.68px) scale(0.879); opacity: 0.83; }
  87.5000% { transform: translate(-50%, -50%) translate(-0.01px, -12.10px) scale(0.901); opacity: 0.85; }
  91.6667% { transform: translate(-50%, -50%) translate(2.39px, -13.70px) scale(0.930); opacity: 0.86; }
  95.8333% { transform: translate(-50%, -50%) translate(4.63px, -14.36px) scale(0.964); opacity: 0.89; }
  100% { transform: translate(-50%, -50%) translate(6.55px, -14.05px) scale(1.000); opacity: 0.91; }
}

@keyframes electron-inner {
  0% { transform: translate(-50%, -50%) translate(5.16px, 7.37px) scale(1.000); opacity: 0.91; }
  4.1667% { transform: translate(-50%, -50%) translate(3.98px, 7.83px) scale(1.036); opacity: 0.93; }
  8.3333% { transform: translate(-50%, -50%) translate(2.53px, 7.75px) scale(1.070); opacity: 0.95; }
  12.5000% { transform: translate(-50%, -50%) translate(0.90px, 7.14px) scale(1.099); opacity: 0.97; }
  16.6667% { transform: translate(-50%, -50%) translate(-0.79px, 6.05px) scale(1.121); opacity: 0.99; }
  20.8333% { transform: translate(-50%, -50%) translate(-2.42px, 4.54px) scale(1.135); opacity: 1.00; }
  25.0000% { transform: translate(-50%, -50%) translate(-3.89px, 2.72px) scale(1.140); opacity: 1.00; }
  29.1667% { transform: translate(-50%, -50%) translate(-5.09px, 0.72px) scale(1.135); opacity: 1.00; }
  33.3333% { transform: translate(-50%, -50%) translate(-5.95px, -1.33px) scale(1.121); opacity: 0.99; }
  37.5000% { transform: translate(-50%, -50%) translate(-6.40px, -3.29px) scale(1.099); opacity: 0.97; }
  41.6667% { transform: translate(-50%, -50%) translate(-6.42px, -5.02px) scale(1.070); opacity: 0.95; }
  45.8333% { transform: translate(-50%, -50%) translate(-5.99px, -6.42px) scale(1.036); opacity: 0.93; }
  50.0000% { transform: translate(-50%, -50%) translate(-5.16px, -7.37px) scale(1.000); opacity: 0.91; }
  54.1667% { transform: translate(-50%, -50%) translate(-3.98px, -7.83px) scale(0.964); opacity: 0.89; }
  58.3333% { transform: translate(-50%, -50%) translate(-2.53px, -7.75px) scale(0.930); opacity: 0.86; }
  62.5000% { transform: translate(-50%, -50%) translate(-0.90px, -7.14px) scale(0.901); opacity: 0.85; }
  66.6667% { transform: translate(-50%, -50%) translate(0.79px, -6.05px) scale(0.879); opacity: 0.83; }
  70.8333% { transform: translate(-50%, -50%) translate(2.42px, -4.54px) scale(0.865); opacity: 0.82; }
  75.0000% { transform: translate(-50%, -50%) translate(3.89px, -2.72px) scale(0.860); opacity: 0.82; }
  79.1667% { transform: translate(-50%, -50%) translate(5.09px, -0.72px) scale(0.865); opacity: 0.82; }
  83.3333% { transform: translate(-50%, -50%) translate(5.95px, 1.33px) scale(0.879); opacity: 0.83; }
  87.5000% { transform: translate(-50%, -50%) translate(6.40px, 3.29px) scale(0.901); opacity: 0.85; }
  91.6667% { transform: translate(-50%, -50%) translate(6.42px, 5.02px) scale(0.930); opacity: 0.86; }
  95.8333% { transform: translate(-50%, -50%) translate(5.99px, 6.42px) scale(0.964); opacity: 0.89; }
  100% { transform: translate(-50%, -50%) translate(5.16px, 7.37px) scale(1.000); opacity: 0.91; }
}

@keyframes electron-he {
  0% { transform: translate(-50%, -50%) translate(14.37px, -5.81px) scale(1.000); opacity: 0.91; }
  4.1667% { transform: translate(-50%, -50%) translate(14.58px, -3.87px) scale(1.036); opacity: 0.93; }
  8.3333% { transform: translate(-50%, -50%) translate(13.80px, -1.67px) scale(1.070); opacity: 0.95; }
  12.5000% { transform: translate(-50%, -50%) translate(12.08px, 0.65px) scale(1.099); opacity: 0.97; }
  16.6667% { transform: translate(-50%, -50%) translate(9.54px, 2.92px) scale(1.121); opacity: 0.99; }
  20.8333% { transform: translate(-50%, -50%) translate(6.34px, 4.99px) scale(1.135); opacity: 1.00; }
  25.0000% { transform: translate(-50%, -50%) translate(2.72px, 6.72px) scale(1.140); opacity: 1.00; }
  29.1667% { transform: translate(-50%, -50%) translate(-1.10px, 8.00px) scale(1.135); opacity: 1.00; }
  33.3333% { transform: translate(-50%, -50%) translate(-4.83px, 8.72px) scale(1.121); opacity: 0.99; }
  37.5000% { transform: translate(-50%, -50%) translate(-8.24px, 8.86px) scale(1.099); opacity: 0.97; }
  41.6667% { transform: translate(-50%, -50%) translate(-11.09px, 8.39px) scale(1.070); opacity: 0.95; }
  45.8333% { transform: translate(-50%, -50%) translate(-13.18px, 7.35px) scale(1.036); opacity: 0.93; }
  50.0000% { transform: translate(-50%, -50%) translate(-14.37px, 5.81px) scale(1.000); opacity: 0.91; }
  54.1667% { transform: translate(-50%, -50%) translate(-14.58px, 3.87px) scale(0.964); opacity: 0.89; }
  58.3333% { transform: translate(-50%, -50%) translate(-13.80px, 1.67px) scale(0.930); opacity: 0.86; }
  62.5000% { transform: translate(-50%, -50%) translate(-12.08px, -0.65px) scale(0.901); opacity: 0.85; }
  66.6667% { transform: translate(-50%, -50%) translate(-9.54px, -2.92px) scale(0.879); opacity: 0.83; }
  70.8333% { transform: translate(-50%, -50%) translate(-6.34px, -4.99px) scale(0.865); opacity: 0.82; }
  75.0000% { transform: translate(-50%, -50%) translate(-2.72px, -6.72px) scale(0.860); opacity: 0.82; }
  79.1667% { transform: translate(-50%, -50%) translate(1.10px, -8.00px) scale(0.865); opacity: 0.82; }
  83.3333% { transform: translate(-50%, -50%) translate(4.83px, -8.72px) scale(0.879); opacity: 0.83; }
  87.5000% { transform: translate(-50%, -50%) translate(8.24px, -8.86px) scale(0.901); opacity: 0.85; }
  91.6667% { transform: translate(-50%, -50%) translate(11.09px, -8.39px) scale(0.930); opacity: 0.86; }
  95.8333% { transform: translate(-50%, -50%) translate(13.18px, -7.35px) scale(0.964); opacity: 0.89; }
  100% { transform: translate(-50%, -50%) translate(14.37px, -5.81px) scale(1.000); opacity: 0.91; }
}

@media (prefers-reduced-motion: reduce) {
  .il-atom::before,
  .electron,
  .atom-nucleus { animation-play-state: paused; }
  .il-atom { animation: none; }
  .il-atom::before { animation: none; }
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
