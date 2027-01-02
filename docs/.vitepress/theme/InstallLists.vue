<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { ADBLOCK, NEON, HELIUM, SCRIPT, subscribeUrl, useCopy, useLive } from './links'

const { meta } = useLive()
const { copied, copy } = useCopy()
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
  <div class="il-wrap">
    <section class="il" aria-label="Neon 五份">
      <header class="il-group">
        <span class="il-group-name il-group-neon">
          <span class="il-atom il-atom-neon" aria-hidden="true">
            <canvas ref="neonCloud" class="atom-cloud" width="72" height="72"></canvas>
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

    <section class="il il-helium-group" aria-label="Helium 五份">
      <header class="il-group">
        <span class="il-group-name il-group-helium">
          <span class="il-atom il-atom-helium" aria-hidden="true">
            <canvas ref="heliumCloud" class="atom-cloud" width="72" height="72"></canvas>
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
      </article>
    </section>

    <section class="il" aria-label="脚本">
      <article class="il-item il-script">
        <header class="il-head">
          <span class="il-atom il-atom-script" aria-hidden="true">
            <canvas ref="scriptCloud" class="atom-cloud" width="72" height="72"></canvas>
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
          <span class="il-name">{{ SCRIPT.name }}</span>
          <span class="il-meta">{{ SCRIPT.meta }}</span>
        </header>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(SCRIPT.url)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === SCRIPT.url }"
            :aria-label="'复制脚本地址'"
            @click="copy(SCRIPT.url)"
          >{{ copied === SCRIPT.url ? '已复制' : '复制' }}</button>
        </div>

        <div class="il-url">
          <code class="il-url-text"><template v-for="(part, i) in urlParts(SCRIPT.proxy)" :key="i">{{ part }}<wbr></template></code>
          <button
            type="button"
            class="il-copy"
            :class="{ done: copied === SCRIPT.proxy }"
            :aria-label="'复制脚本代理地址'"
            @click="copy(SCRIPT.proxy)"
          >{{ copied === SCRIPT.proxy ? '已复制' : '复制' }}</button>
        </div>

        <div class="il-acts">
          <a class="il-add" :href="SCRIPT.url">安装 <span aria-hidden="true">↗</span></a>
        </div>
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

.il-group-neon .il-atom {
  color: var(--ctp-latte-yellow);
  --nuc-a-hi: #fff0bd;
  --nuc-a: #e99a16;
  --nuc-a-lo: #8a4b00;
  --nuc-b-hi: #fff8de;
  --nuc-b: #f1c052;
  --nuc-b-lo: #a46b11;
  --nuc-ink: #4d2700;
}
.il-group-helium .il-atom {
  color: var(--ctp-latte-teal);
  --nuc-a-hi: #c2faf5;
  --nuc-a: #0f9496;
  --nuc-a-lo: #07595c;
  --nuc-b-hi: #e2fffc;
  --nuc-b: #2abdb4;
  --nuc-b-lo: #0b7574;
  --nuc-ink: #033c3f;
}
.dark .il-group-neon .il-atom {
  color: var(--ctp-mocha-yellow);
  --nuc-a-hi: #fff2c8;
  --nuc-a: #e6b450;
  --nuc-a-lo: #96600f;
  --nuc-b-hi: #fffae8;
  --nuc-b: #f2cd70;
  --nuc-b-lo: #b2791c;
  --nuc-ink: #3c2000;
}
.dark .il-group-helium .il-atom {
  color: var(--ctp-mocha-teal);
  --nuc-a-hi: #d5fffa;
  --nuc-a: #4fc9bc;
  --nuc-a-lo: #1a7a75;
  --nuc-b-hi: #edfffc;
  --nuc-b: #74ddd2;
  --nuc-b-lo: #2c978e;
  --nuc-ink: #063a3c;
}
.il-script .il-atom {
  color: var(--ctp-latte-blue);
  --nuc-a-hi: #dbe7ff;
  --nuc-a: #3b6fe8;
  --nuc-a-lo: #1d43ad;
  --nuc-b-hi: #eef4ff;
  --nuc-b: #7098f8;
  --nuc-b-lo: #3059ca;
  --nuc-ink: #0d2365;
}
.dark .il-script .il-atom {
  color: var(--ctp-mocha-blue);
  --nuc-a-hi: #e2ecff;
  --nuc-a: #6c8ef5;
  --nuc-a-lo: #3654c4;
  --nuc-b-hi: #f4f8ff;
  --nuc-b: #93adff;
  --nuc-b-lo: #4c6ddc;
  --nuc-ink: #0a1c55;
}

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
.il-malware {
  --il-accent: #e64553;
  --il-soft: rgba(230, 69, 83, 0.1);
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
