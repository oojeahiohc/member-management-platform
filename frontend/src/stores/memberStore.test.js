import { beforeEach, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

import * as memberApi from '../api/memberApi'
import { useMemberStore } from './memberStore'

// 1. 각 테스트에서 새로운 Pinia 인스턴스 사용
beforeEach(() => {
    setActivePinia(createPinia())
})

// 2. 회원 목록 조회 테스트
it('회원 목록을 조회한다', async () => {
    // 실제 API 요청 대신 회원 한 명을 반환
    vi.spyOn(memberApi, 'getMembers').mockResolvedValue({
        data: [
            {
                member_id: 1,
                name: '홍길동'
            }
        ]
    })

    const store = useMemberStore()

    // 회원 목록 조회 Action 실행
    await store.loadMembers()

    // State에 회원 한 명이 저장되었는지 확인
    expect(store.members).toHaveLength(1)
})

// 3. 회원 삭제 및 목록 재조회 테스트
it('삭제한 뒤 서버 목록을 다시 읽는다', async () => {
    // 회원 삭제 성공 및 삭제 후 빈 목록 반환
    const remove = vi.spyOn(memberApi, 'deleteMember').mockResolvedValue({})
    const get = vi.spyOn(memberApi, 'getMembers').mockResolvedValue({ data: [] })

    const store = useMemberStore()

    // 삭제 전 회원 목록 설정
    store.members = [
        { member_id: 1, name: '홍길동' }
    ]

    // 회원 삭제 Action 실행
    await store.removeMember(1)

    // 회원 번호 1로 삭제 API 함수 호출 확인
    expect(remove).toHaveBeenCalledWith(1)

    // 삭제 후 목록 조회 API 함수 호출 횟수 확인
    expect(get).toHaveBeenCalledOnce()

    // Getter를 통해 삭제 후 전체 회원 수 확인
    expect(store.memberCount).toBe(0)
})

// 4. 회원 목록 조회 실패 테스트
it('조회 실패 후 로딩을 종료한다', async () => {
    // 테스트 중 예상된 오류의 Console 출력 방지
    vi.spyOn(console, 'error').mockImplementation(() => {})

    // 회원 목록 조회 실패 상황 재현
    vi.spyOn(memberApi, 'getMembers').mockRejectedValue(new Error('조회 실패'))

    const store = useMemberStore()

    await store.loadMembers()

    // 오류 메시지 및 Loading 종료 여부 확인
    expect(store.errorMessage).toBe('회원 목록을 불러오지 못했습니다.')
    expect(store.loading).toBe(false)
})