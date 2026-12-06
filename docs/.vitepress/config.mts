import { defineConfig } from 'vitepress'

export default defineConfig({
  lang: 'zh-CN',
  title: 'FusionBlock',
  description: '合并二十八份上游清单的中文 AdGuard 广告拦截规则，每八小时自动重建。',
  base: '/FusionBlock/',
  head: [
    // 图标换过一次（旧版是 F 字）。浏览器对 favicon 缓存极粘，链接带版本号强制刷新
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/FusionBlock/favicon.svg?v=2' }],
    ['link', { rel: 'icon', type: 'image/png', sizes: '32x32', href: '/FusionBlock/favicon-32.png?v=2' }],
    ['link', { rel: 'icon', type: 'image/x-icon', href: '/FusionBlock/favicon.ico?v=2' }],
    ['link', { rel: 'apple-touch-icon', href: '/FusionBlock/apple-touch-icon.png?v=2' }],
    ['meta', { name: 'theme-color', content: '#1e1e2e' }]
  ],
  ignoreDeadLinks: false,
  themeConfig: {
    logo: '/favicon.svg?v=2',
    nav: [
      { text: '安装', link: '/guide/install', activeMatch: '/guide/' },
      { text: '地址与格式', link: '/guide/feeds' },
      { text: '常见问题', link: '/guide/faq' }
    ],
    sidebar: [
      {
        text: '指南',
        items: [
          {
            text: '安装',
            link: '/guide/install',
            items: [
              { text: 'AdGuard for Android', link: '/guide/install/android' },
              { text: 'AdGuard for Windows', link: '/guide/install/windows' },
              { text: 'AdGuard for Mac', link: '/guide/install/mac' },
              { text: 'AdGuard for iOS', link: '/guide/install/ios' },
              { text: '浏览器扩展', link: '/guide/install/ext' },
              { text: 'AdGuard Home', link: '/guide/install/home' },
              { text: 'dnsmasq / OpenWrt / SmartDNS', link: '/guide/install/dnsmasq' },
              { text: 'AdAway / Pi-hole / hosts', link: '/guide/install/hosts' },
              { text: 'Clash / mihomo', link: '/guide/install/clash' },
              { text: 'Surge', link: '/guide/install/surge' },
              { text: 'Quantumult X', link: '/guide/install/qx' }
            ]
          },
          { text: '地址与格式', link: '/guide/feeds' },
          { text: '常见问题', link: '/guide/faq' }
        ]
      },
      {
        text: '项目',
        items: [{ text: '许可 · 致谢 · 赞赏', link: '/license' }]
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
      message: '规则由 CI 生成，请勿手改产物文件 · 主题配色 Catppuccin',
      copyright: '脚本部分 MIT · 规则版权归各上游作者'
    }
  }
})
