import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', () => {

    // 1. State
    // JWT는 HttpOnly Cookie에 저장하므로 Store에 포함하지 않음
    const username = ref('')  // 인증된 사용자 아이디
    const csrfToken = ref('') // 데이터 변경 요청의 CSRF Token

    // 2. Getter: 인증 여부에 따른 화면 제어
    const isAuthenticated = computed(() => {
        return username.value !== ''
    })

    // 3. 사용자 아이디 및 CSRF Token 저장
    function setUser(data) {
        username.value = data.username
        csrfToken.value = data.csrf_token
    }

    // 4. Client 인증 상태 초기화(실제 로그아웃은 Backend API에서 처리)
    function clearUser() {
        username.value = ''
        csrfToken.value = ''
    }

    return {
        username,
        csrfToken,
        isAuthenticated,
        setUser,
        clearUser
    }
})
