<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { ADBLOCK, NEON, HELIUM, SCRIPT, subscribeUrl, useCopy, useLive } from './links'

const { meta } = useLive()
const { copied, copy } = useCopy()
const neonCloud = ref(null)
const heliumCloud = ref(null)
let stopClouds = null

function createField(canvas, { count, minR, maxR, speedMin, speedMax }) {
  const size = 36
  const center = size / 2
  const TAU = Math.PI * 2
  const ctx = canvas.getContext('2d')
  const dpr = Math.min(window.devicePixelRatio || 1, 3)
  canvas.width = Math.round(size * dpr)
  canvas.height = Math.round(size * dpr)
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

  const trailLife = 0.13 + Math.random() * 0.04
  let now = 0
  let frame = 0
  let rgb = [255, 255, 255]
  let solid = 'rgb(255,255,255)'

  function refreshColor() {
    const raw = getComputedStyle(canvas).color || ''
    const m = raw.match(/[\d.]+/g)
    if (m && m.length >= 3) {
      rgb = [+m[0], +m[1], +m[2]]
      solid = `rgb(${rgb[0]},${rgb[1]},${rgb[2]})`
    }
  }

  const rgba = (a) => `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${a})`
  const randSpeed = () => speedMin + Math.random() * (speedMax - speedMin)

  function randomPoint() {
    const angle = Math.random() * TAU
    const radius = minR + Math.sqrt(Math.random()) * (maxR - minR)
    return {
      x: center + Math.cos(angle) * radius,
      y: center + Math.sin(angle) * radius,
    }
  }

  function nextTarget(fromX, fromY) {
    for (let i = 0; i < 10; i++) {
      const q = randomPoint()
      const d = Math.hypot(q.x - fromX, q.y - fromY)
      if (d >= 3.6 && d <= 22) return q
    }
    return randomPoint()
  }

  const particles = Array.from({ length: count }, () => {
    const start = randomPoint()
    const p = {
      x: start.x,
      y: start.y,
      tx: 0,
      ty: 0,
      nx: 0,
      ny: 0,
      speed: randSpeed(),
      trail: [],
    }
    const t1 = nextTarget(p.x, p.y)
    p.tx = t1.x
    p.ty = t1.y
    const t2 = nextTarget(p.tx, p.ty)
    p.nx = t2.x
    p.ny = t2.y

    const dx = p.tx - p.x
    const dy = p.ty - p.y
    const d = Math.hypot(dx, dy) || 1
    const ux = dx / d
    const uy = dy / d
    const samples = 10
    for (let k = samples; k >= 1; k--) {
      const t = -(k / samples) * trailLife
      p.trail.push({
        x: p.x + ux * p.speed * t,
        y: p.y + uy * p.speed * t,
        t,
      })
    }
    return p
  })

  function draw() {
    ctx.clearRect(0, 0, size, size)
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'

    // 预测轨道：当前位置 → 当前目标 → 下一个目标，虚线且向外变淡
    ctx.strokeStyle = solid
    ctx.lineWidth = 0.9
    ctx.setLineDash([1.25, 1.95])
    for (const p of particles) {
      ctx.globalAlpha = 0.5
      ctx.beginPath()
      ctx.moveTo(p.x, p.y)
      ctx.lineTo(p.tx, p.ty)
      ctx.stroke()
      ctx.globalAlpha = 0.2
      ctx.beginPath()
      ctx.moveTo(p.tx, p.ty)
      ctx.lineTo(p.nx, p.ny)
      ctx.stroke()
    }
    ctx.setLineDash([])
    ctx.globalAlpha = 1

    // 已经走过的拖尾
    for (const p of particles) {
      const pts = p.trail
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1]
        const b = pts[i]
        const age = now - (a.t + b.t) / 2
        const fade = Math.max(0, Math.min(1, 1 - age / trailLife))
        if (fade <= 0) continue
        const ease = fade * fade
        ctx.beginPath()
        ctx.moveTo(a.x, a.y)
        ctx.lineTo(b.x, b.y)
        ctx.strokeStyle = solid
        ctx.globalAlpha = 0.66 * ease
        ctx.lineWidth = 0.45 + 1.35 * fade
        ctx.stroke()
        ctx.globalAlpha = 0.14 * ease
        ctx.lineWidth = 0.7 + 2.8 * fade
        ctx.stroke()
      }

      ctx.globalAlpha = 1
      const glow = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, 4.6)
      glow.addColorStop(0, rgba(0.52))
      glow.addColorStop(0.4, rgba(0.18))
      glow.addColorStop(1, rgba(0))
      ctx.fillStyle = glow
      ctx.beginPath()
      ctx.arc(p.x, p.y, 4.6, 0, TAU)
      ctx.fill()

      const core = ctx.createRadialGradient(p.x - 0.45, p.y - 0.45, 0, p.x, p.y, 1.5)
      core.addColorStop(0, 'rgba(255,255,255,1)')
      core.addColorStop(0.42, rgba(1))
      core.addColorStop(1, rgba(0.35))
      ctx.fillStyle = core
      ctx.beginPath()
      ctx.arc(p.x, p.y, 1.5, 0, TAU)
      ctx.fill()
    }
    ctx.globalAlpha = 1
  }

  function step(dt) {
    now += dt
    frame++
    if (frame % 30 === 0) refreshColor()

    for (const p of particles) {
      let remaining = p.speed * dt
      let guard = 0
      while (remaining > 0 && guard++ < 4) {
        const dx = p.tx - p.x
        const dy = p.ty - p.y
        const dist = Math.hypot(dx, dy)
        if (dist <= remaining + 0.0001) {
          p.x = p.tx
          p.y = p.ty
          remaining -= dist
          p.tx = p.nx
          p.ty = p.ny
          const nt = nextTarget(p.x, p.y)
          p.nx = nt.x
          p.ny = nt.y
          p.speed = randSpeed()
        } else if (dist > 0.0001) {
          p.x += (dx / dist) * remaining
          p.y += (dy / dist) * remaining
          remaining = 0
        } else {
          remaining = 0
        }
      }

      p.trail.push({ x: p.x, y: p.y, t: now })
      while (p.trail.length > 2 && now - p.trail[0].t > trailLife) p.trail.shift()
      if (p.trail.length > 24) p.trail.shift()
    }

    draw()
  }

  refreshColor()
  draw()
  return { step, draw }
}

onMounted(() => {
  const fields = []
  if (neonCloud.value) {
    fields.push(createField(neonCloud.value, {
      count: 10, minR: 2.4, maxR: 15.4, speedMin: 95, speedMax: 185,
    }))
  }
  if (heliumCloud.value) {
    fields.push(createField(heliumCloud.value, {
      count: 2, minR: 2.2, maxR: 15.2, speedMin: 105, speedMax: 195,
    }))
  }

  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (reduce) {
    fields.forEach((f) => f.draw())
    stopClouds = () => {}
    return
  }

  let raf = 0
  let last = performance.now()
  const tick = (time) => {
    const dt = Math.min(0.04, Math.max(0.001, (time - last) / 1000))
    last = time
    for (const f of fields) f.step(dt)
    raf = requestAnimationFrame(tick)
  }
  raf = requestAnimationFrame(tick)
  stopClouds = () => cancelAnimationFrame(raf)
})

onBeforeUnmount(() => {
  if (stopClouds) stopClouds()
  stopClouds = null
})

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
            <canvas ref="neonCloud" class="atom-cloud" width="72" height="72"></canvas>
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
            <canvas ref="heliumCloud" class="atom-cloud" width="72" height="72"></canvas>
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
}

.il-atom::before {
  content: '';
  position: absolute;
  inset: 14px;
  z-index: 0;
  border-radius: 50%;
  background: currentColor;
  opacity: 0.07;
  filter: blur(4px);
}

.atom-cloud {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: block;
  width: 36px;
  height: 36px;
  pointer-events: none;
}

.atom-nucleus {
  position: absolute;
  top: 50%;
  left: 50%;
  z-index: 2;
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
