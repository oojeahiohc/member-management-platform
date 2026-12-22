import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'

// Application 생성 -> Pinia 등록 -> Router 등록 -> DOM 연결
createApp(App).use(createPinia()).use(router).mount('#app')