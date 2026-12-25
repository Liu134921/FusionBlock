import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vitepress'

export default defineConfig({
  lang: 'zh-CN',
  title: 'FusionBlock',
  description: '25 份上游合并成的四份 AdGuard 列表，去掉重复和会误伤的规则，每 8 小时重建。',
  base: '/',
  appearance: true,
  head: [
    // 图标换过一次（旧版是 F 字）。浏览器对 favicon 缓存极粘，链接带版本号强制刷新
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg?v=2' }],
    ['link', { rel: 'icon', type: 'image/png', sizes: '32x32', href: '/favicon-32.png?v=2' }],
    ['link', { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico?v=2' }],
    ['link', { rel: 'apple-touch-icon', href: '/apple-touch-icon.png?v=2' }],
    ['meta', { name: 'color-scheme', content: 'light dark' }],
    ['meta', { name: 'theme-color', content: '#eff1f5', media: '(prefers-color-scheme: light)' }],
    ['meta', { name: 'theme-color', content: '#1e1e2e', media: '(prefers-color-scheme: dark)' }],
    ['link', { rel: 'preload', as: 'font', type: 'font/woff2', href: '/assets/fonts/lxgw-wenkai-regular.woff2', crossorigin: '' }],
    // 慢网时 CSS 还没到，也先铺对底色，避免深色模式闪白
    ['style', {}, 'html{background:#eff1f5}html.dark{background:#1e1e2e}body{margin:0}']
  ],
  ignoreDeadLinks: false,
  markdown: {
    theme: { light: 'catppuccin-latte', dark: 'catppuccin-mocha' }
  },
  vite: {
    resolve: {
      alias: [
        {
          find: /^.*\/VPSwitchAppearance\.vue$/,
          replacement: fileURLToPath(new URL('./theme/VPSwitchAppearance.vue', import.meta.url))
        }
      ]
    }
  },
  themeConfig: {
    logo: '/favicon.svg?v=2',
    nav: [
      { text: '安装', link: '/install', activeMatch: '/install' },
      { text: '关于', link: '/about', activeMatch: '/about' },
      { text: '打赏', link: '/support' },
      { text: '许可', link: '/license' }
    ],
    sidebar: [
      {
        text: '文档',
        items: [
          { text: '安装', link: '/install' },
          { text: '关于项目', link: '/about' }
        ]
      },
      {
        text: '项目',
        items: [
          { text: '打赏', link: '/support' },
          { text: '许可与致谢', link: '/license' }
        ]
      }
    ],
    socialLinks: [
      { icon: 'github', link: 'https://github.com/Liu134921/FusionBlock' }
    ],
    outline: { level: [2, 3], label: '本页内容' },
    docFooter: { prev: '上一页', next: '下一页' },
    returnToTopLabel: '回到顶部',
    sidebarMenuLabel: '目录',
    darkModeSwitchLabel: '主题',
    lightModeSwitchTitle: '切换到浅色模式',
    darkModeSwitchTitle: '切换到深色模式',
    editLink: {
      pattern: 'https://github.com/Liu134921/FusionBlock/edit/main/docs/:path',
      text: '在 GitHub 上编辑此页'
    },
    search: {
      provider: 'local',
      options: {
        translations: {
          button: { buttonText: '搜索文档', buttonAriaLabel: '搜索文档' },
          modal: {
            noResultsText: '没有找到结果',
            resetButtonTitle: '清除查询条件',
            displayDetails: '显示详细列表',
            footer: {
              selectText: '选择',
              navigateText: '切换',
              closeText: '关闭'
            }
          }
        }
      }
    },
    footer: {
      message: '四份 AdGuard 列表 · 每 8 小时由 CI 重建 · 主题 Catppuccin',
      copyright: '脚本部分 MIT · 规则版权归各上游作者'
    }
  }
})
