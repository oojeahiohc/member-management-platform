// 1. 공통 Axios 인스턴스 불러오기
import http from './http'

// 2. 회원 조회
// 전체 회원 조회
export function getMembers() {
    return http.get('/members')
}

// 특정 회원 조회
export function getMember(id) {
    return http.get('/members/' + id)
}

// 3. 회원 등록
export function createMember(member) {
    return http.post('/members', member)
}

// 4. 회원 수정
export function updateMember(id, member) {
    return http.put('/members/' + id, member)
}

// 5. 회원 삭제
export function deleteMember(id) {
    return http.delete('/members/' + id)
}
