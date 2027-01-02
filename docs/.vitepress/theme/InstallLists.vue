<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { ADBLOCK, NEON, HELIUM, SCRIPT, subscribeUrl, useCopy, useLive } from './links'

const { meta } = useLive()
const { copied, copy } = useCopy()
const mode = ref('neon')

const neonCloud = ref(null)
const heliumCloud = ref(null)
const scriptCloud = ref(null)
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

  const spriteSize = 10
  const sprite = document.createElement('canvas')
  sprite.width = Math.round(spriteSize * dpr)
  sprite.height = Math.round(spriteSize * dpr)
  const sctx = sprite.getContext('2d')

  const trailLife = 0.22 + Math.random() * 0.06
  const spinDir = Math.random() < 0.5 ? 1 : -1
  let now = 0
  let frame = 0
  let rgb = [255, 255, 255]
  let solid = 'rgb(255,255,255)'
  let spriteColor = ''

  function buildSprite() {
    sctx.setTransform(1, 0, 0, 1, 0, 0)
    sctx.clearRect(0, 0, sprite.width, sprite.height)
    const scale = sprite.width / spriteSize
    sctx.setTransform(scale, 0, 0, scale, 0, 0)
    const half = spriteSize / 2

    const glow = sctx.createRadialGradient(half, half, 0, half, half, 4)
    glow.addColorStop(0, rgba(0.42))
    glow.addColorStop(0.45, rgba(0.14))
    glow.addColorStop(1, rgba(0))
    sctx.fillStyle = glow
    sctx.beginPath()
    sctx.arc(half, half, 4, 0, TAU)
    sctx.fill()

    const core = sctx.createRadialGradient(half - 0.4, half - 0.4, 0, half, half, 1.35)
    core.addColorStop(0, 'rgba(255,255,255,1)')
    core.addColorStop(0.42, rgba(1))
    core.addColorStop(1, rgba(0.32))
    sctx.fillStyle = core
    sctx.beginPath()
    sctx.arc(half, half, 1.35, 0, TAU)
    sctx.fill()
  }

  function refreshColor(force = false) {
    const raw = getComputedStyle(canvas).color || ''
    if (raw === spriteColor && !force) return
    const m = raw.match(/[\d.]+/g)
    if (!m || m.length < 3) return
    rgb = [+m[0], +m[1], +m[2]]
    solid = `rgb(${rgb[0]},${rgb[1]},${rgb[2]})`
    spriteColor = raw
    buildSprite()
  }

  const rgba = (a) => `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${a})`
  const randSpeed = () => speedMin + Math.random() * (speedMax - speedMin)

  function makeSeg(a0, r0, speed) {
    const sweep = 0.5 + Math.random() * 0.95
    const drift = (Math.random() - 0.5) * 11
    const r1 = Math.max(minR, Math.min(maxR, r0 + drift))
    const avgR = Math.max(1.6, (r0 + r1) / 2)
    return {
      a0,
      r0,
      a1: a0 + spinDir * sweep,
      r1,
      dur: (sweep * avgR) / speed,
    }
  }

  function sample(seg, u) {
    const ang = seg.a0 + (seg.a1 - seg.a0) * u
    const ease = u * u * (3 - 2 * u)
    const rad = seg.r0 + (seg.r1 - seg.r0) * ease
    return {
      x: center + Math.cos(ang) * rad,
      y: center + Math.sin(ang) * rad,
    }
  }

  const particles = Array.from({ length: count }, () => {
    const theta = Math.random() * TAU
    const r = minR + Math.random() * (maxR - minR)
    const speed = randSpeed()
    const cur = makeSeg(theta, r, speed)
    const next = makeSeg(cur.a1, cur.r1, speed)
    const u = Math.random()
    const pt = sample(cur, u)
    return {
      cur,
      next,
      u,
      x: pt.x,
      y: pt.y,
      speed,
      trail: [],
    }
  })

  function strokeArc(seg, u0, u1, alpha) {
    const steps = 10
    ctx.globalAlpha = alpha
    ctx.beginPath()
    for (let i = 0; i <= steps; i++) {
      const pt = sample(seg, u0 + (u1 - u0) * (i / steps))
      if (i === 0) ctx.moveTo(pt.x, pt.y)
      else ctx.lineTo(pt.x, pt.y)
    }
    ctx.stroke()
  }

  function draw() {
    ctx.clearRect(0, 0, size, size)
    ctx.lineCap = 'round'
    ctx.lineJoin = 'round'

    // 预测轨道：只保留当前剩余弧和一小段下一弧，虚线更细更淡
    ctx.strokeStyle = solid
    ctx.lineWidth = 0.8
    ctx.setLineDash([1.05, 1.85])
    for (const p of particles) {
      strokeArc(p.cur, p.u, 1, 0.42)
      const sweep = Math.abs(p.next.a1 - p.next.a0)
      const preview = Math.min(1, 0.8 / Math.max(sweep, 0.001))
      strokeArc(p.next, 0, preview, 0.16)
    }
    ctx.setLineDash([])

    // 弧形拖尾：细一些、渐细渐隐，电子本体用缓存贴图
    ctx.strokeStyle = solid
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
        ctx.globalAlpha = 0.7 * ease
        ctx.lineWidth = 0.4 + 1.25 * fade
        ctx.stroke()
      }
      ctx.globalAlpha = 1
      ctx.drawImage(sprite, p.x - spriteSize / 2, p.y - spriteSize / 2, spriteSize, spriteSize)
    }
    ctx.globalAlpha = 1
  }

  function step(dt) {
    now += dt
    frame++
    if (frame % 30 === 0) refreshColor()

    for (const p of particles) {
      let left = dt
      let guard = 0
      while (left > 0 && guard++ < 8) {
        const rest = (1 - p.u) * p.cur.dur
        if (left < rest) {
          p.u += left / p.cur.dur
          left = 0
        } else {
          left -= rest
          p.cur = p.next
          p.u = 0
          p.next = makeSeg(p.cur.a1, p.cur.r1, p.speed)
        }
      }
      if (p.u > 1) p.u = 1

      const pt = sample(p.cur, p.u)
      p.x = pt.x
      p.y = pt.y
      p.trail.push({ x: p.x, y: p.y, t: now })
      while (p.trail.length > 2 && now - p.trail[0].t > trailLife) p.trail.shift()
      if (p.trail.length > 30) p.trail.shift()
    }

    draw()
  }

  refreshColor(true)
  draw()
  return { canvas, step, draw, visible: true }
}

onMounted(() => {
  const fields = []
  if (neonCloud.value) {
    fields.push(createField(neonCloud.value, {
      count: 10, minR: 2.4, maxR: 15.4, speedMin: 55, speedMax: 110,
    }))
  }
  if (heliumCloud.value) {
    fields.push(createField(heliumCloud.value, {
      count: 2, minR: 2.2, maxR: 15.2, speedMin: 60, speedMax: 115,
    }))
  }
  if (scriptCloud.value) {
    fields.push(createField(scriptCloud.value, {
      count: 3, minR: 2.6, maxR: 15.3, speedMin: 55, speedMax: 110,
    }))
  }

  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (reduce) {
    fields.forEach((f) => f.draw())
    stopClouds = () => {}
    return
  }

  let raf = 0
  let running = false
  let last = 0
  const anyActive = () => !document.hidden && fields.some((f) => f.visible !== false)

  const tick = (time) => {
    if (!running) return
    const dt = Math.min(0.04, Math.max(0.001, (time - last) / 1000))
    last = time
    let active = false
    for (const f of fields) {
      if (f.visible === false) continue
      f.step(dt)
      active = true
    }
    if (!active || document.hidden) {
      running = false
      raf = 0
      return
    }
    raf = requestAnimationFrame(tick)
  }

  const start = () => {
    if (running || !anyActive()) return
    running = true
    last = performance.now()
    raf = requestAnimationFrame(tick)
  }

  const stop = () => {
    running = false
    if (raf) cancelAnimationFrame(raf)
    raf = 0
  }

  let io = null
  if ('IntersectionObserver' in window) {
    io = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        const f = fields.find((x) => x.canvas === entry.target)
        if (f) f.visible = entry.isIntersecting
      }
      if (anyActive()) start()
      else stop()
    }, { threshold: 0.01 })
    for (const f of fields) io.observe(f.canvas)
  }

  const onVis = () => {
    if (document.hidden) stop()
    else start()
  }
  document.addEventListener('visibilitychange', onVis)
  start()

  stopClouds = () => {
    stop()
    document.removeEventListener('visibilitychange', onVis)
    if (io) io.disconnect()
  }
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
  <div class="fb-install">
    <div class="il-tabs" role="group" aria-label="选择列表版本">
      <button
        type="button"
        class="il-tab"
        :aria-pressed="mode === 'neon'"
        @click="mode = 'neon'"
      >
        <span class="il-atom il-atom-neon" aria-hidden="true">
          <canvas ref="neonCloud" class="atom-cloud"></canvas>
          <svg class="atom-nucleus nucleus-neon" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
            <defs>
              <radialGradient id="fb-ne-a" cx="34%" cy="28%" r="72%">
                <stop offset="0" stop-color="var(--nuc-a-hi)"/>
                <stop offset=".48" stop-color="var(--nuc-a)"/>
                <stop offset="1" stop-color="var(--nuc-a-lo)"/>
              </radialGradient>
              <radialGradient id="fb-ne-b" cx="34%" cy="28%" r="72%">
                <stop offset="0" stop-color="var(--nuc-b-hi)"/>
                <stop offset=".48" stop-color="var(--nuc-b)"/>
                <stop offset="1" stop-color="var(--nuc-b-lo)"/>
              </radialGradient>
              <clipPath id="fb-ne-clip">
                <circle cx="5.2" cy="6.1" r="4.5"/>
                <circle cx="10.6" cy="6.0" r="4.4"/>
                <circle cx="7.8" cy="10.4" r="4.6"/>
              </clipPath>
            </defs>
            <g clip-path="url(#fb-ne-clip)">
              <circle cx="5.2" cy="6.1" r="4.5" fill="url(#fb-ne-a)" stroke="var(--nuc-a-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <circle cx="10.6" cy="6.0" r="4.4" fill="url(#fb-ne-b)" stroke="var(--nuc-b-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <circle cx="7.8" cy="10.4" r="4.6" fill="url(#fb-ne-a)" stroke="var(--nuc-a-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <g class="nucleus-mark" style="font-size: 6.6px">
                <text x="8.22" y="10.55" text-anchor="middle" class="mark-lip">Ne</text>
                <text x="8" y="10.25" text-anchor="middle" class="mark-ink">Ne</text>
              </g>
            </g>
          </svg>
        </span>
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
        <span class="il-atom il-atom-helium" aria-hidden="true">
          <canvas ref="heliumCloud" class="atom-cloud"></canvas>
          <svg class="atom-nucleus nucleus-helium" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
            <defs>
              <radialGradient id="fb-he-a" cx="34%" cy="28%" r="72%">
                <stop offset="0" stop-color="var(--nuc-a-hi)"/>
                <stop offset=".48" stop-color="var(--nuc-a)"/>
                <stop offset="1" stop-color="var(--nuc-a-lo)"/>
              </radialGradient>
              <radialGradient id="fb-he-b" cx="34%" cy="28%" r="72%">
                <stop offset="0" stop-color="var(--nuc-b-hi)"/>
                <stop offset=".48" stop-color="var(--nuc-b)"/>
                <stop offset="1" stop-color="var(--nuc-b-lo)"/>
              </radialGradient>
              <clipPath id="fb-he-clip">
                <circle cx="5.2" cy="6.1" r="4.5"/>
                <circle cx="10.6" cy="6.0" r="4.4"/>
                <circle cx="7.8" cy="10.4" r="4.6"/>
              </clipPath>
            </defs>
            <g clip-path="url(#fb-he-clip)">
              <circle cx="5.2" cy="6.1" r="4.5" fill="url(#fb-he-a)" stroke="var(--nuc-a-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <circle cx="10.6" cy="6.0" r="4.4" fill="url(#fb-he-b)" stroke="var(--nuc-b-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <circle cx="7.8" cy="10.4" r="4.6" fill="url(#fb-he-a)" stroke="var(--nuc-a-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <g class="nucleus-mark" style="font-size: 6.1px">
                <text x="8.22" y="10.42" text-anchor="middle" class="mark-lip">He</text>
                <text x="8" y="10.1" text-anchor="middle" class="mark-ink">He</text>
              </g>
            </g>
          </svg>
        </span>
        <span class="il-tab-text">
          <span class="il-tab-name">Helium</span>
        </span>
      </button>
    </div>

    <Transition name="il-panel" mode="out-in">
      <section v-if="mode === 'neon'" key="neon" class="il-panel" aria-label="Neon 列表">
        <ul class="il-list">
          <li v-for="(id, idx) in ADBLOCK" :key="'neon-' + id" class="il-row" :class="'il-' + id.toLowerCase()" :style="{ '--i': idx }">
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
          <li v-for="(id, idx) in ADBLOCK" :key="'helium-' + id" class="il-row" :class="'il-' + id.toLowerCase()" :style="{ '--i': idx }">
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
        <span class="il-atom il-atom-script" aria-hidden="true">
          <canvas ref="scriptCloud" class="atom-cloud"></canvas>
          <svg class="atom-nucleus nucleus-lithium" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
            <defs>
              <radialGradient id="fb-li-a" cx="34%" cy="28%" r="72%">
                <stop offset="0" stop-color="var(--nuc-a-hi)"/>
                <stop offset=".48" stop-color="var(--nuc-a)"/>
                <stop offset="1" stop-color="var(--nuc-a-lo)"/>
              </radialGradient>
              <radialGradient id="fb-li-b" cx="34%" cy="28%" r="72%">
                <stop offset="0" stop-color="var(--nuc-b-hi)"/>
                <stop offset=".48" stop-color="var(--nuc-b)"/>
                <stop offset="1" stop-color="var(--nuc-b-lo)"/>
              </radialGradient>
              <clipPath id="fb-li-clip">
                <circle cx="5.2" cy="6.1" r="4.5"/>
                <circle cx="10.6" cy="6.0" r="4.4"/>
                <circle cx="7.8" cy="10.4" r="4.6"/>
              </clipPath>
            </defs>
            <g clip-path="url(#fb-li-clip)">
              <circle cx="5.2" cy="6.1" r="4.5" fill="url(#fb-li-a)" stroke="var(--nuc-a-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <circle cx="10.6" cy="6.0" r="4.4" fill="url(#fb-li-b)" stroke="var(--nuc-b-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <circle cx="7.8" cy="10.4" r="4.6" fill="url(#fb-li-a)" stroke="var(--nuc-a-lo)" stroke-opacity=".22" stroke-width=".28"/>
              <g class="nucleus-mark" style="font-size: 6.6px">
                <text x="8.22" y="10.55" text-anchor="middle" class="mark-lip">Li</text>
                <text x="8" y="10.25" text-anchor="middle" class="mark-ink">Li</text>
              </g>
            </g>
          </svg>
        </span>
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
  display: block;
  overflow: visible;
  transform: translate(-50%, -50%);
  pointer-events: none;
}

.nucleus-neon {
  width: 12px;
  height: 12px;
}

.nucleus-lithium {
  width: 10.5px;
  height: 10.5px;
}

.nucleus-helium {
  width: 9.5px;
  height: 9.5px;
}

.nucleus-mark {
  font-family: var(--vp-font-family-base);
  font-weight: 800;
  letter-spacing: -0.04em;
  pointer-events: none;
  user-select: none;
}

.nucleus-mark .mark-lip {
  fill: rgba(255, 255, 255, 0.42);
}

.nucleus-mark .mark-ink {
  fill: var(--nuc-ink);
  opacity: 0.9;
}

.il-atom-neon {
  color: var(--ctp-latte-yellow);
  --nuc-a-hi: #fff0bd;
  --nuc-a: #e99a16;
  --nuc-a-lo: #8a4b00;
  --nuc-b-hi: #fff8de;
  --nuc-b: #f1c052;
  --nuc-b-lo: #a46b11;
  --nuc-ink: #4d2700;
}

.il-atom-helium {
  color: var(--ctp-latte-teal);
  --nuc-a-hi: #c2faf5;
  --nuc-a: #0f9496;
  --nuc-a-lo: #07595c;
  --nuc-b-hi: #e2fffc;
  --nuc-b: #2abdb4;
  --nuc-b-lo: #0b7574;
  --nuc-ink: #033c3f;
}

.il-atom-script {
  color: var(--ctp-latte-blue);
  --nuc-a-hi: #dbe7ff;
  --nuc-a: #3b6fe8;
  --nuc-a-lo: #1d43ad;
  --nuc-b-hi: #eef4ff;
  --nuc-b: #7098f8;
  --nuc-b-lo: #3059ca;
  --nuc-ink: #0d2365;
}

.dark .il-atom-neon {
  color: var(--ctp-mocha-yellow);
  --nuc-a-hi: #fff2c8;
  --nuc-a: #e6b450;
  --nuc-a-lo: #96600f;
  --nuc-b-hi: #fffae8;
  --nuc-b: #f2cd70;
  --nuc-b-lo: #b2791c;
  --nuc-ink: #3c2000;
}

.dark .il-atom-helium {
  color: var(--ctp-mocha-teal);
  --nuc-a-hi: #d5fffa;
  --nuc-a: #4fc9bc;
  --nuc-a-lo: #1a7a75;
  --nuc-b-hi: #edfffc;
  --nuc-b: #74ddd2;
  --nuc-b-lo: #2c978e;
  --nuc-ink: #063a3c;
}

.dark .il-atom-script {
  color: var(--ctp-mocha-blue);
  --nuc-a-hi: #e2ecff;
  --nuc-a: #6c8ef5;
  --nuc-a-lo: #3654c4;
  --nuc-b-hi: #f4f8ff;
  --nuc-b: #93adff;
  --nuc-b-lo: #4c6ddc;
  --nuc-ink: #0a1c55;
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
  --il-accent: var(--vp-c-brand-1);
  --il-soft: var(--vp-c-brand-soft);
  margin: 0;
  padding: 15px 18px 15px 17px;
  border-left: 3px solid var(--il-accent);
  background: linear-gradient(90deg, var(--il-soft), transparent 30%);
  animation: il-row-in 380ms var(--ease-open) both;
  animation-delay: calc(var(--i, 0) * 32ms);
}

.il-row + .il-row {
  border-top: 1px solid var(--vp-c-divider);
}

.il-row.il-ads {
  --il-accent: var(--vp-c-brand-1);
  --il-soft: var(--vp-c-brand-soft);
}

.il-row.il-privacy {
  --il-accent: #179299;
  --il-soft: rgba(23, 146, 153, 0.1);
}

.il-row.il-phishing {
  --il-accent: #df8e1d;
  --il-soft: rgba(223, 142, 29, 0.1);
}

.il-row.il-malware {
  --il-accent: #e64553;
  --il-soft: rgba(230, 69, 83, 0.1);
}

.il-row.il-annoyance {
  --il-accent: #8839ef;
  --il-soft: rgba(136, 57, 239, 0.09);
}

.dark .il-row.il-privacy {
  --il-accent: var(--ctp-mocha-teal);
  --il-soft: hsla(189, 71%, 73%, 0.12);
}

.dark .il-row.il-phishing {
  --il-accent: var(--ctp-mocha-yellow);
  --il-soft: hsla(41, 86%, 83%, 0.12);
}

.dark .il-row.il-malware {
  --il-accent: var(--ctp-mocha-red);
  --il-soft: hsla(343, 81%, 75%, 0.12);
}

.dark .il-row.il-annoyance {
  --il-accent: var(--ctp-mocha-mauve);
  --il-soft: hsla(267, 84%, 81%, 0.12);
}

.il-row-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 9px;
}

.il-row-head .il-name {
  display: inline-flex;
  align-items: center;
  gap: 8px;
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
  width: 7px;
  height: 7px;
  flex: none;
  border-radius: 50%;
  background: var(--il-accent);
  box-shadow: 0 0 0 3px var(--il-soft);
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
  --il-accent: #1e66f5;
  --il-soft: rgba(30, 102, 245, 0.08);
  margin-top: 24px;
  padding: 18px;
  border: 1px solid var(--vp-c-divider);
  border-left: 3px solid var(--il-accent);
  border-radius: 14px;
  background: linear-gradient(90deg, var(--il-soft), transparent 30%), var(--vp-c-bg-soft);
}

.dark .il-script {
  --il-accent: var(--ctp-mocha-blue);
  --il-soft: hsla(217, 92%, 76%, 0.12);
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
