import DefaultTheme from 'vitepress/theme'
import BuildStatus from './BuildStatus.vue'
import InstallLists from './InstallLists.vue'
import Layout from './Layout.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    app.component('BuildStatus', BuildStatus)
    app.component('InstallLists', InstallLists)
  }
}
