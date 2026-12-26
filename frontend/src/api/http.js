import axios from 'axios'
import { useAuthStore } from '../stores/authStore'


// 1. 공통 Axios 인스턴스 생성
const http = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL
})


// 2. Request Interceptor
http.interceptors.request.use(config => {
    const auth = useAuthStore()

    // 요청 당시의 인증 상태 저장
    config.authMarker = auth.csrfToken

    // 데이터 변경 요청에 CSRF Token 첨부
    if (
        ['post', 'put', 'patch', 'delete'].includes(config.method) &&
        !['/login', '/signup'].includes(config.url) &&
        auth.csrfToken
    ) {
        config.headers['X-CSRF-Token'] = auth.csrfToken
    }

    // 현재 계정이 선택한 조직 ID 첨부
    const orgId = sessionStorage.getItem('orgId')
    const orgUsername = sessionStorage.getItem('orgUsername')

    if (
        auth.isAuthenticated &&
        orgId &&
        orgUsername === auth.username
    ) {
        config.headers['X-Organization'] = orgId
    }

    return config
})


// 3. Response Interceptor
http.interceptors.response.use(
    response => response,

    error => {
        const auth = useAuthStore()

        // 현재 인증 상태에서 발생한 401만 공통 처리
        if (
            error.response?.status === 401 &&
            !['/login', '/signup', '/auth/me'].includes(error.config?.url) &&
            auth.csrfToken &&
            error.config?.authMarker === auth.csrfToken
        ) {
            auth.clearUser()

            location.replace('/login')
        }

        // 403은 각 API 호출부 및 Router에서 처리
        return Promise.reject(error)
    }
)

export default http