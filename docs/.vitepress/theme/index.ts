import DefaultTheme from 'vitepress/theme'
import FormatLinks from './FormatLinks.vue'
import HomeStats from './HomeStats.vue'
import LinkList from './LinkList.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('FormatLinks', FormatLinks)
    app.component('HomeStats', HomeStats)
    app.component('LinkList', LinkList)
  }
}
