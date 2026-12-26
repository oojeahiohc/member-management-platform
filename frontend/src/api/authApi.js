import http from './http'


// 회원가입
export function signup(form) {
    return http.post('/signup', form)
}


// 로그인
export function login(form) {
    return http.post('/login', form)
}


// 인증 상태 조회
export function getCurrentUser() {
    return http.get('/auth/me')
}


// 로그아웃
export function logout() {
    return http.post('/logout')
}


// 비밀번호 변경
export function changePassword(form) {
    return http.put('/password', form)
}