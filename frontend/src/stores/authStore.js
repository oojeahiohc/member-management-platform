import { computed, ref } from 'vue'
import { defineStore } from 'pinia'


export const useAuthStore = defineStore('auth', () => {

    // 1. 로그인 상태
    const username = ref('')
    const csrfToken = ref('')

    const isAuthenticated = computed(() => {
        return username.value !== ''
    })


    // 2. 조직 선택 정보 초기화
    function clearOrganization() {
        sessionStorage.removeItem('orgId')
        sessionStorage.removeItem('orgUsername')
    }


    // 3. 인증 정보 저장
    function setUser(data) {
        // 이전 계정의 조직 선택 정보 제거
        if (sessionStorage.getItem('orgUsername') !== data.username) {
            clearOrganization()
        }

        username.value = data.username
        csrfToken.value = data.csrf_token
    }


    // 4. 로그인 성공 처리
    function startSession(data) {
        clearOrganization()
        setUser(data)
    }


    // 5. 현재 조직 선택
    function selectOrganization(id) {
        sessionStorage.setItem('orgId', String(id))
        sessionStorage.setItem('orgUsername', username.value)
    }


    // 6. 인증 상태 초기화
    function clearUser() {
        username.value = ''
        csrfToken.value = ''

        clearOrganization()
    }


    return {
        username,
        csrfToken,
        isAuthenticated,
        setUser,
        startSession,
        selectOrganization,
        clearOrganization,
        clearUser
    }
})