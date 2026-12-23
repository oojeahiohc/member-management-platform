import axios from 'axios'
import { useAuthStore } from '../stores/authStore'

// 1. 공통 Axios 인스턴스 생성
const http = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL
})

// 2. Request Interceptor: CSRF Token 첨부
http.interceptors.request.use(config => {
    const auth = useAuthStore()

    // 요청 시점의 인증 상태를 구분하는 Axios 내부 값(HTTP Header로 전송되지 않음)
    config.authMarker = auth.csrfToken

    // JWT Cookie는 Browser가 자동 첨부하고 CSRF Token은 데이터 변경 요청에만 직접 첨부
    if (['post', 'put', 'patch', 'delete'].includes(config.method) &&
        config.url !== '/login' && auth.csrfToken) {
        config.headers['X-CSRF-Token'] = auth.csrfToken
    }

    return config
})

// 3. Response Interceptor: 인증 실패 처리
http.interceptors.response.use(
    response => response,

    error => {
        const auth = useAuthStore()

        // 현재 인증 상태에서 발생한 401만 공통 처리
        // 로그인·인증 상태 조회의 401과 403은 각 API 호출부에서 처리
        if (
            error.response?.status === 401 &&
            error.config?.url !== '/login' &&
            error.config?.url !== '/auth/me' &&
            auth.csrfToken &&
            error.config?.authMarker === auth.csrfToken
        ) {
            auth.clearUser()

            location.replace(
                '/login?redirect=' + encodeURIComponent(location.pathname)
            )
        }

        return Promise.reject(error)
    }
)

export default http
