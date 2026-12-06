import DefaultTheme from 'vitepress/theme'
import FormatLinks from './FormatLinks.vue'
import HomeStats from './HomeStats.vue'
import BuildReport from './BuildReport.vue'
import PackChips from './PackChips.vue'
import InstallSteps from './InstallSteps.vue'
import SubscribeFlow from './SubscribeFlow.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('FormatLinks', FormatLinks)
    app.component('HomeStats', HomeStats)
    app.component('BuildReport', BuildReport)
    app.component('PackChips', PackChips)
    app.component('InstallSteps', InstallSteps)
    app.component('SubscribeFlow', SubscribeFlow)
  }
}
