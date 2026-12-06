<script setup>
import { computed, ref } from 'vue'

// 每个平台各给一组编号步骤，点标签切换。菜单名以 AdGuard 官方知识库为准
const tabs = [
  {
    id: 'android',
    label: 'AdGuard for Android',
    hint: '手机上效果最好的一种装法',
    steps: [
      {
        t: '打开自定义过滤器',
        d: '设置 → 过滤器 → 自定义过滤器，点右下角 +。'
      },
      {
        t: '按 URL 添加你要的那几份',
        d: 'Ads、Privacy、Phishing、Annoyance、DNS 各自独立，取哪几份由你定。地址在「地址与格式」页按三种格式分组列着，手机上长按复制即可。'
      },
      {
        t: '白名单不用单独订',
        d: '手写例外已经并进主列表的「例外规则」段，误杀修复随主列表下发。之前叠的其它列表留着会增加重叠，排查时不容易看出是哪条拦的。'
      },
      {
        t: '重启一次',
        d: '让 AdGuard 重建索引。首次加载 10 MB 会卡几秒，建完缓存就正常。'
      }
    ]
  },
  {
    id: 'windows',
    label: 'AdGuard for Windows',
    hint: '桌面版没有手机端那种右下角加号，走过滤器编辑器',
    steps: [
      {
        t: '打开过滤器编辑器',
        d: '「设置 → 应用设置 → 过滤器编辑器」，里面把过滤器分成 Ad Blocking、Privacy、Language-specific、Custom 等类，自己加的列表落在 Custom 里。'
      },
      {
        t: '按 URL 添加订阅',
        d: '在 Custom 分类里粘贴「地址与格式」页复制来的地址，五份地址和手机端一模一样。'
      },
      {
        t: 'DNS 包接在 DNS 保护上',
        d: 'FusionBlock-DNS.txt 走「防护 → DNS 保护」。Windows 版能吃 hosts 风格语法，拦截模式在高级设置里可选返回 REFUSED、NXDOMAIN 或自定义 IP。'
      },
      {
        t: '开机之后是否还在过滤',
        d: '从 7.12 起，除非同时开了「系统启动时打开 AdGuard」，AdGuard 开机后以被动闲置模式运行，要立刻过滤得开「在系统启动时启用过滤」。'
      }
    ]
  },
  {
    id: 'mac',
    label: 'AdGuard for Mac',
    hint: '过滤器和用户规则都在 Filters 这一个面板里',
    steps: [
      {
        t: '列表左下角的 +',
        d: 'AdGuard → Filters 面板，点列表左下角的加号粘贴订阅地址，官方文档原话是 "To add a filter, click + in the lower left corner of the list"。'
      },
      {
        t: '用户规则在同一屏',
        d: 'Filters 面板往下就是 User rules，点加号建一条，右键菜单可以导入导出。临时放行加一条 @@||例子^ 就够，不必另订白名单。'
      }
    ]
  },
  {
    id: 'ios',
    label: 'AdGuard for iOS',
    hint: 'Safari 里走内容拦截器，Safari 外只有 DNS 过滤这一条路',
    steps: [
      {
        t: 'Safari protection 按 URL 加',
        d: '盾牌图标 → Safari protection → Filters → Custom 分类，按 URL 添加。这个分类默认是空的。'
      },
      {
        t: 'Safari 之外只有 DNS 过滤',
        d: '防护 → DNS protection → DNS filtering → DNS filters → Add a filter → 粘贴地址 → Next → Add。官方文档写明这里既能加自定义 DNS 过滤器也能加 hosts 文件，所以 FusionBlock-DNS.txt 和 hosts 导出都能挂上去。'
      },
      {
        t: '规则量受容器上限约束',
        d: 'iOS 版把规则分成 General、Privacy、Social、Security、Custom、Other 六个内容拦截容器，iOS 15 起单个容器上限从 5 万条提到 15 万条，合计约 90 万条。AdGuard 官方同时注明：一起开太多过滤器反而会让拦截质量下降。'
      },
      {
        t: '这些入口在免费版里没有',
        d: '官方文档把自定义过滤器、安全过滤器、自定义 DNS 设置都列在付费功能里，和 AdGuard Pro 功能一致。'
      }
    ]
  },
  {
    id: 'home',
    label: 'AdGuard Home',
    hint: '跑在 NAS / 路由器上，覆盖局域网内所有设备',
    steps: [
      {
        t: '添加订阅地址',
        d: '过滤器 → DNS 黑名单 → 添加订阅地址，填和手机端一样的地址。'
      },
      {
        t: 'DNS 加强包在这里正好用得上',
        d: '36 万条纯域名是域名层的深度合并，Home 这类场景吃得住；同样的量级放到手机上主要是多担体积。'
      }
    ]
  },
  {
    id: 'ext',
    label: '浏览器扩展',
    hint: 'uBlock Origin / AdGuard 扩展都能订',
    steps: [
      {
        t: '在扩展的自定义过滤器里按 URL 添加',
        d: 'uBlock Origin：面板的「过滤器列表」页最下方是自定义列表入口，粘贴订阅地址就能加。AdGuard 扩展也支持按 URL 添加自定义过滤器。'
      },
      {
        t: '注意效果边界',
        d: '浏览器扩展只拦浏览器内的请求，App 内的广告拦不到，效果有限。'
      }
    ]
  }
]

const active = ref('android')
const tab = computed(() => tabs.find((t) => t.id === active.value))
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
  padding: 0;
  border: 1px solid var(--vp-c-divider);
  border-radius: 8px;
  background: var(--vp-c-bg-soft);
  padding: 6px 16px;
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
</style>
