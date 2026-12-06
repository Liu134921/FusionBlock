<script setup>
import { computed, ref } from 'vue'
import { ITEMS, useCopy, useLive } from './links'

// 每个平台一组步骤 + 这个平台真要用的地址，都在同一个标签页里，不用跳页找链接
const tabs = [
  {
    id: 'android',
    label: 'AdGuard for Android',
    hint: '手机上效果最好的一种装法',
    steps: [
      { t: '打开自定义过滤器', d: '设置 → 过滤器 → 自定义过滤器，点右下角 +。' },
      { t: '按 URL 添加', d: '选「按 URL 添加」，把下面要的那几份逐条粘进去。' },
      { t: '重启一次', d: '让 AdGuard 重建索引。首次加载 10 MB 会卡几秒，建完缓存就正常。' }
    ],
    links: ['Ads', 'Privacy', 'Phishing', 'Annoyance', 'DNS'],
    linkNote: '手写例外已经内置在 Ads 里，不用另外订白名单。'
  },
  {
    id: 'windows',
    label: 'AdGuard for Windows',
    hint: '桌面版没有手机端那个加号，走过滤器编辑器',
    steps: [
      {
        t: '打开过滤器编辑器',
        d: '设置 → 应用设置 → 过滤器编辑器，自己加的列表落在 Custom 分类里。'
      },
      { t: 'Custom 分类按 URL 添加', d: '五份地址和手机端一模一样。' },
      {
        t: 'DNS 那份接在 DNS 保护上',
        d: '「防护 → DNS 保护」，拦截模式（REFUSED / NXDOMAIN / 自定义 IP）在高级设置里选。'
      },
      {
        t: '开机后是否还在过滤',
        d: '7.12 起默认不自动过滤，要开「在系统启动时启用过滤」。'
      }
    ],
    links: ['Ads', 'Privacy', 'Phishing', 'Annoyance', 'DNS'],
    linkNote: '前四条进过滤器编辑器，FusionBlock-DNS.txt 进 DNS 保护。'
  },
  {
    id: 'mac',
    label: 'AdGuard for Mac',
    hint: '过滤器和用户规则都在 Filters 这一个面板里',
    steps: [
      {
        t: '列表左下角的 +',
        d: 'AdGuard → Filters 面板，点加号粘贴订阅地址。'
      },
      {
        t: '用户规则在同一屏',
        d: 'Filters 面板往下是 User rules，临时放行加一条 @@||例子^ 就够。'
      }
    ],
    links: ['Ads', 'Privacy', 'Phishing', 'Annoyance', 'DNS'],
    linkNote: 'DNS 那份也能挂到 Mac 版的 DNS 保护上。'
  },
  {
    id: 'ios',
    label: 'AdGuard for iOS',
    hint: 'Safari 里走内容拦截器，Safari 外只有 DNS 过滤',
    steps: [
      {
        t: 'Safari 里',
        d: '盾牌图标 → Safari protection → Filters → Custom 分类，按 URL 添加。这个分类默认是空的。'
      },
      {
        t: 'Safari 外',
        d: '防护 → DNS protection → DNS filtering → DNS filters → Add a filter → 粘贴地址 → Next → Add。这一栏官方写明既能加 DNS 过滤器也能加 hosts 文件。'
      },
      {
        t: '量级和入口',
        d: '规则分进六个内容拦截容器，iOS 15 起单容器上限 15 万条、合计约 90 万条；自定义过滤器和自定义 DNS 属于付费功能。'
      }
    ],
    links: ['Ads', 'Privacy', 'Phishing', 'Annoyance', 'DNS', 'hosts'],
    linkNote: '前四条进 Safari protection，后两条进 DNS filters。'
  },
  {
    id: 'home',
    label: 'AdGuard Home',
    hint: '跑在 NAS / 路由器上，覆盖局域网内所有设备',
    steps: [
      { t: '添加订阅地址', d: '过滤器 → DNS 黑名单 → 添加订阅地址。' },
      {
        t: '只吃域名层',
        d: '## 元素隐藏在 Home 里没有意义，所以给它的是 DNS 这份纯域名列表。'
      }
    ],
    links: ['DNS'],
    linkNote: '想要钓鱼域和追踪域，也可以把上面几份一起加进来，Home 会自动只读其中的域名规则。'
  },
  {
    id: 'ext',
    label: '浏览器扩展',
    hint: 'uBlock Origin / AdGuard 扩展都能订，但拦不到 App 内广告',
    steps: [
      {
        t: '按 URL 添加自定义过滤器',
        d: 'uBlock Origin：面板「过滤器列表」页最下方是自定义列表入口。AdGuard 扩展同样支持按 URL 添加。'
      }
    ],
    links: ['Ads', 'Privacy', 'Phishing', 'Annoyance'],
    linkNote: '元素隐藏只在这四份里，域名层那份扩展用不上。'
  }
]

const active = ref('android')
const tab = computed(() => tabs.find((t) => t.id === active.value))
const { meta } = useLive()
const { copied, copy } = useCopy()
</script>

<template>
  <div class="is">
    <div class="is-tabs" role="tablist">
      <button
        v-for="t in tabs"
        :key="t.id"
        type="button"
        role="tab"
        class="is-tab"
        :class="{ on: active === t.id }"
        :aria-selected="active === t.id"
        @click="active = t.id"
      >
        {{ t.label }}
      </button>
    </div>
    <p class="is-hint">{{ tab.hint }}</p>
    <ol class="is-steps">
      <li v-for="(s, i) in tab.steps" :key="s.t" class="is-step">
        <span class="is-num">{{ i + 1 }}</span>
        <div class="is-body">
          <div class="is-t">{{ s.t }}</div>
          <div class="is-d">{{ s.d }}</div>
        </div>
      </li>
    </ol>
    <div class="is-links">
      <div class="is-lhead">
        <span class="is-ltitle">这个平台要用的地址</span>
        <span class="is-lnote">{{ tab.linkNote }}</span>
      </div>
      <div class="is-lrow" v-for="id in tab.links" :key="id">
        <div class="is-lmain">
          <span class="is-lname">{{ ITEMS[id].label }}</span>
          <span class="is-lurl">{{ ITEMS[id].url }}</span>
        </div>
        <span class="is-lmeta">{{ meta(id) }}</span>
        <button
          type="button"
          class="is-lcopy"
          :class="{ done: copied === ITEMS[id].url }"
          @click="copy(ITEMS[id].url)"
        >
          {{ copied === ITEMS[id].url ? '已复制' : '复制' }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.is-tabs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin: 14px 0 0;
}
.is-tab {
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-2);
  border-radius: 6px;
  padding: 8px 14px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.is-tab:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.is-tab.on {
  background: var(--vp-c-brand-1);
  border-color: var(--vp-c-brand-1);
  color: #1e1e2e;
  font-weight: 600;
}
.is-hint {
  margin: 12px 0 0;
  font-size: 12.5px;
  color: var(--vp-c-text-3);
}
.is-steps {
  list-style: none;
  margin: 12px 0 0;
  padding: 6px 16px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
}
.is-step {
  display: flex;
  gap: 12px;
  padding: 12px 0;
  position: relative;
}
.is-step:not(:last-child)::after {
  content: '';
  position: absolute;
  left: 11px;
  top: 34px;
  bottom: -6px;
  width: 1px;
  background: var(--vp-c-divider);
}
.is-num {
  width: 23px;
  height: 23px;
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: var(--vp-c-brand-soft);
  border: 1px solid var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
  font-size: 12px;
  font-weight: 700;
  font-family: var(--vp-font-family-mono);
}
.is-t {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.is-d {
  margin-top: 3px;
  font-size: 12.5px;
  line-height: 1.65;
  color: var(--vp-c-text-2);
}
.is-links {
  margin: 12px 0 0;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  overflow: hidden;
}
.is-lhead {
  padding: 12px 16px;
  border-bottom: 1px solid var(--vp-c-divider);
  display: flex;
  align-items: baseline;
  gap: 10px;
  flex-wrap: wrap;
}
.is-ltitle {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--vp-c-brand-1);
}
.is-lnote {
  font-size: 11.5px;
  color: var(--vp-c-text-3);
}
.is-lrow {
  display: grid;
  grid-template-columns: 1fr auto auto;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
}
.is-lrow + .is-lrow {
  border-top: 1px solid var(--vp-c-divider);
}
.is-lmain {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.is-lname {
  font-family: var(--vp-font-family-mono);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--vp-c-text-1);
}
.is-lurl {
  font-family: var(--vp-font-family-mono);
  font-size: 10.5px;
  line-height: 1.55;
  color: var(--vp-c-text-3);
  word-break: break-all;
}
.is-lmeta {
  font-family: var(--vp-font-family-mono);
  font-size: 11px;
  color: var(--vp-c-text-3);
  white-space: nowrap;
}
.is-lcopy {
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  border-radius: 6px;
  min-height: 28px;
  padding: 0 12px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: border-color 0.15s, color 0.15s, background 0.15s;
}
.is-lcopy:hover {
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
.is-lcopy.done {
  background: var(--vp-c-brand-soft);
  border-color: var(--vp-c-brand-1);
  color: var(--vp-c-brand-1);
}
@media (max-width: 768px) {
  .is-lrow {
    grid-template-columns: 1fr auto;
  }
  .is-lmeta {
    grid-row: 2;
    grid-column: 1;
  }
  .is-lcopy {
    grid-row: 2;
    grid-column: 2;
  }
}
</style>
