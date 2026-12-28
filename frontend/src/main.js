import { createApp } from 'vue'
import { createPinia } from 'pinia'
import PrimeVue from 'primevue/config'
import App from './App.vue'
import router from './router'
import MemberlyPreset from './styles/primevueTheme'
import 'primeicons/primeicons.css'
import './styles/reset.css'
import './styles/variables.css'
import './styles/base.css'
import './styles/components.css'
import './styles/layout.css'
import './styles/members.css'
import './styles/forms.css'
import './styles/dashboard.css'

// Application 생성 -> Pinia 등록 -> Plugin 등록 ->Router 등록 -> DOM 연결
createApp(App)
    .use(createPinia())
    .use(PrimeVue, {
        locale: {
            aria: { close: '닫기' },
            emptyMessage: '선택 가능한 항목이 없습니다.',
            selectionMessage: '{0}개 선택',
            emptySelectionMessage: '선택한 항목 없음'
        },
        theme: {
            preset: MemberlyPreset,
            options: {
                darkModeSelector: false
            }
        }
    })
    .use(router)
    .mount('#app')
