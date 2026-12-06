<script setup>
import { computed, ref } from 'vue'

// 三个平台各给一组编号步骤，点标签切换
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
        d: 'Ads、Privacy、Phishing、Annoyance、DNS 各自独立，取哪几份由你定。地址在订阅地址页，手机上也能直接用上面的「一键添加」。'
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
        d: 'uBlock Origin：设置 → 过滤器列表 → 自定义，导入订阅地址。'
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
