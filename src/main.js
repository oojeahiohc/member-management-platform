import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// Application 생성 -> Router 등록 -> DOM 연결
createApp(App).use(router).mount('#app')