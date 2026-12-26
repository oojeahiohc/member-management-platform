import http from './http'

// 1. 활성화 상태별 회원 목록 조회
export function getMembers(active = true) {
    return http.get('/members', {
        params: {
            active
        }
    })
}

// 2. 회원 상세 조회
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

// 5. 회원 활성화 상태 변경
export function updateMemberStatus(id, active) {
    return http.patch('/members/' + id + '/status', {
        active
    })
}