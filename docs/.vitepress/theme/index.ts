import DefaultTheme from 'vitepress/theme'
import SubscribeCard from './SubscribeCard.vue'
import OneClickAdd from './OneClickAdd.vue'
import './custom.css'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('SubscribeCard', SubscribeCard)
    app.component('OneClickAdd', OneClickAdd)
  }
}
