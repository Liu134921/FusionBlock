import DefaultTheme from 'vitepress/theme'
import SubscribeCard from './SubscribeCard.vue'
import OneClickAdd from './OneClickAdd.vue'
import BuildReport from './BuildReport.vue'
import PackChips from './PackChips.vue'
import InstallSteps from './InstallSteps.vue'
import SubscribeFlow from './SubscribeFlow.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('SubscribeCard', SubscribeCard)
    app.component('OneClickAdd', OneClickAdd)
    app.component('BuildReport', BuildReport)
    app.component('PackChips', PackChips)
    app.component('InstallSteps', InstallSteps)
    app.component('SubscribeFlow', SubscribeFlow)
  }
}
