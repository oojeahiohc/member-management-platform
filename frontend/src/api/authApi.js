import http from './http'

// 1. 로그인
export function login(form) {
    return http.post('/login', form)
}

// 2. 인증 상태 조회
export function getCurrentUser() {
    return http.get('/auth/me')
}

// 3. 로그아웃
export function logout() {
    return http.post('/logout')
}
