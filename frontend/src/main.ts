import { createApp } from 'vue'
import '@fontsource/sofia-sans-extra-condensed/900.css'
import '@fontsource/golos-text/400.css'
import '@fontsource/golos-text/600.css'
import '@fontsource/playfair-display/400-italic.css'
import './styles/base.css'
import App from './App.vue'
import { router } from './router'

createApp(App).use(router).mount('#app')
