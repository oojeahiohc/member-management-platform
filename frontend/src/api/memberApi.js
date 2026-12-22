import http from './http'

// 회원 목록 조회
export function getMembers() {
    return http.get('/members')
}

// 회원 상세 조회
export function getMember(id) {
    return http.get('/members/' + id)
}

// 회원 등록
export function createMember(member) {
    return http.post('/members', member)
}

// 회원 수정
export function updateMember(id, member) {
    return http.put('/members/' + id, member)
}

// 회원 삭제
export function deleteMember(id) {
    return http.delete('/members/' + id)
}