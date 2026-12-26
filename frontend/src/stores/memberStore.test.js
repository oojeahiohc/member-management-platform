import { beforeEach, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

import * as memberApi from '../api/memberApi'
import { useMemberStore } from './memberStore'

// 1. 각 테스트의 Mock 및 Pinia 초기화
beforeEach(() => {
    vi.restoreAllMocks()

    setActivePinia(createPinia())
})

// 2. 기본 활성 회원 조회 테스트
it('활성 회원 목록을 조회한다', async () => {

    const get = vi.spyOn(memberApi, 'getMembers').mockResolvedValue({
        data: [
            {
                member_id: 1,
                name: '홍길동',
                active: true
            }
        ]
    })

    const store = useMemberStore()

    await store.loadMembers()

    expect(get).toHaveBeenCalledWith(true)

    expect(store.members).toHaveLength(1)
    expect(store.memberCount).toBe(1)

})

// 3. 비활성 회원 조회 테스트
it('비활성 회원 목록을 조회한다', async () => {

    const get = vi.spyOn(memberApi, 'getMembers').mockResolvedValue({
        data: [
            {
                member_id: 2,
                name: '김철수',
                active: false
            }
        ]
    })

    const store = useMemberStore()

    await store.loadMembers(false)

    expect(get).toHaveBeenCalledWith(false)
    expect(store.activeFilter).toBe(false)
    expect(store.members).toHaveLength(1)

})

// 4. 회원 비활성화 테스트
it('회원 비활성화 이후 활성 회원 목록을 다시 조회한다', async () => {

    const update = vi.spyOn(
        memberApi,
        'updateMemberStatus'
    ).mockResolvedValue({})

    const get = vi.spyOn(memberApi, 'getMembers').mockResolvedValue({
        data: []
    })

    const store = useMemberStore()

    store.members = [
        {
            member_id: 1,
            name: '홍길동',
            active: true
        }
    ]

    await store.changeMemberStatus(1, false)

    expect(update).toHaveBeenCalledWith(1, false)
    expect(get).toHaveBeenCalledWith(true)
    expect(store.memberCount).toBe(0)

})

// 5. 회원 재활성화 테스트
it('회원 재활성화 이후 비활성 회원 목록을 다시 조회한다', async () => {

    const update = vi.spyOn(
        memberApi,
        'updateMemberStatus'
    ).mockResolvedValue({})

    const get = vi.spyOn(memberApi, 'getMembers').mockResolvedValue({
        data: []
    })

    const store = useMemberStore()

    store.activeFilter = false

    await store.changeMemberStatus(2, true)

    expect(update).toHaveBeenCalledWith(2, true)
    expect(get).toHaveBeenCalledWith(false)
    expect(store.memberCount).toBe(0)

})

// 6. 회원 목록 조회 실패 테스트
it('조회 실패 후 로딩을 종료한다', async () => {

    vi.spyOn(console, 'error').mockImplementation(() => { })

    vi.spyOn(memberApi, 'getMembers').mockRejectedValue(
        new Error('조회 실패')
    )

    const store = useMemberStore()

    await store.loadMembers()

    expect(store.errorMessage).toBe(
        '회원 목록을 불러오지 못했습니다.'
    )

    expect(store.loading).toBe(false)

})