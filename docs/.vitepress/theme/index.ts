import DefaultTheme from 'vitepress/theme'
import FormatLinks from './FormatLinks.vue'
import HomeStats from './HomeStats.vue'
import PackChips from './PackChips.vue'
import InstallSteps from './InstallSteps.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('FormatLinks', FormatLinks)
    app.component('HomeStats', HomeStats)
    app.component('PackChips', PackChips)
    app.component('InstallSteps', InstallSteps)
  }
}
