import { expect, it } from 'vitest'
import { nextTick, ref } from 'vue'
import { useMemberSearch } from './useMemberSearch'

it('조직별 회원 번호 내림차순을 기본으로 표시하고 번호 검색을 지원한다', async () => {
    const members = ref([
        { member_id: 6, member_no: 1, name: '가' },
        { member_id: 12, member_no: 2, name: '다' },
        { member_id: 20, member_no: 10, name: '나' }
    ])
    const columns = ref([{ id: 7, label: '사용자 정의 항목' }])
    const search = useMemberSearch(members, columns)

    expect(search.selected.value).toBe('member_no')
    expect(search.descending.value).toBe(true)
    expect(search.matches.value.map(member => member.member_no)).toEqual([10, 2, 1])

    columns.value = []
    await nextTick()
    expect(search.selected.value).toBe('member_no')

    search.descending.value = false
    expect(search.matches.value.map(member => member.member_no)).toEqual([1, 2, 10])
    search.keyword.value = '10'
    expect(search.matches.value.map(member => member.member_no)).toEqual([10])
})

it('등록일을 검색하고 날짜순으로 정렬하며 미확인 등록일을 마지막에 표시한다', async () => {
    const members = ref([
        { member_no: 1, registered_date: '2026-03-15' },
        { member_no: 2, registered_date: null },
        { member_no: 3, registered_date: '2025-12-31' },
        { member_no: 4, registered_date: '2026-10-02' }
    ])
    const columns = ref([{ id: 7, label: '사용자 정의 항목' }])
    const search = useMemberSearch(members, columns)
    search.selected.value = 'registered_date'

    expect(search.matches.value.map(member => member.member_no)).toEqual([4, 1, 3, 2])
    search.descending.value = false
    expect(search.matches.value.map(member => member.member_no)).toEqual([3, 1, 4, 2])

    columns.value = []
    await nextTick()
    expect(search.selected.value).toBe('registered_date')
    search.keyword.value = '2026-03'
    expect(search.matches.value.map(member => member.member_no)).toEqual([1])
})

it('미입력 필터는 선택한 항목의 빈 값만 표시하고 기존 검색어는 해제 시 복원한다', async () => {
    const members = ref([
        { member_no: 1, registered_date: null, extra: { '7': 0 } },
        { member_no: 2, registered_date: '2026-03-15', extra: {} },
        { member_no: 3, registered_date: '2026-03-16', extra: { '7': '' } },
        { member_no: 4, registered_date: '2026-03-17', extra: { '7': null } },
        { member_no: 5, registered_date: '2026-03-18', extra: { '7': 10 } }
    ])
    const search = useMemberSearch(members, ref([{ id: 7, label: '점수' }]))
    search.selected.value = '7'
    search.keyword.value = '0'
    await nextTick()
    expect(search.matches.value.map(member => member.member_no)).toEqual([5, 1])

    search.page.value = 2
    search.missingOnly.value = true
    await nextTick()
    expect(search.page.value).toBe(1)
    expect(search.matches.value.map(member => member.member_no)).toEqual([2, 3, 4])

    search.selected.value = 'registered_date'
    expect(search.matches.value.map(member => member.member_no)).toEqual([1])

    search.selected.value = '7'
    search.missingOnly.value = false
    expect(search.keyword.value).toBe('0')
    expect(search.matches.value.map(member => member.member_no)).toEqual([5, 1])
})

// 1. 전체 조회 목록에서 검색하는지 확인
it('현재 페이지와 관계없이 전체 목록에서 검색한다', async () => {
    const members = ref(
        Array.from({ length: 11 }, (_, index) => ({
            member_id: index + 1,
            member_no: index + 1,
            name: index === 10 ? '페이지확인' : `회원${index + 1}`
        }))
    )

    const columns = ref([])
    const search = useMemberSearch(members, columns)

    search.selected.value = 'name'
    await nextTick()
    expect(search.pages.value).toBe(2)

    search.page.value = 2
    search.keyword.value = '페이지확인'

    await nextTick()

    expect(search.page.value).toBe(1)
    expect(search.matches.value).toHaveLength(1)
    expect(search.pagedMembers.value[0].name).toBe('페이지확인')
})

// 2. 숫자 정렬 및 미입력 값 처리 확인
it('숫자 순서로 정렬하고 미입력 값은 마지막에 배치한다', () => {
    const members = ref([
        { member_id: 1, extra: { '7': 10 } },
        { member_id: 2, extra: { '7': 0 } },
        { member_id: 3, extra: {} },
        { member_id: 4, extra: { '7': 2 } }
    ])

    const columns = ref([
        { id: 7, label: 'PPD' }
    ])

    const search = useMemberSearch(members, columns)

    search.selected.value = '7'
    search.descending.value = false

    // 오름차순: 0, 2, 10, 미입력
    expect(
        search.matches.value.map(member => member.member_id)
    ).toEqual([2, 4, 1, 3])

    search.descending.value = true

    // 내림차순: 10, 2, 0, 미입력
    expect(
        search.matches.value.map(member => member.member_id)
    ).toEqual([1, 4, 2, 3])

    // 원본 배열 순서 유지
    expect(
        members.value.map(member => member.member_id)
    ).toEqual([1, 2, 3, 4])
})

// 3. 페이지 수 감소 시 유효한 페이지로 이동하는지 확인
it('마지막 페이지가 사라지면 이전 페이지로 이동한다', async () => {
    const members = ref(
        Array.from({ length: 21 }, (_, index) => ({
            member_id: index + 1,
            member_no: index + 1,
            name: `회원${index + 1}`
        }))
    )

    const search = useMemberSearch(members, ref([]))

    search.page.value = 3

    expect(search.pages.value).toBe(3)

    members.value.pop()

    await nextTick()

    expect(search.pages.value).toBe(2)
    expect(search.page.value).toBe(2)
})

// 4. 검색 기준 항목이 사라지면 이름 검색으로 변경하는지 확인
it('검색 기준 항목이 사라지면 이름으로 변경한다', async () => {
    const members = ref([])
    const columns = ref([
        { id: 7, label: 'PPD' }
    ])

    const search = useMemberSearch(members, columns)

    search.selected.value = '7'

    columns.value = []

    await nextTick()

    expect(search.selected.value).toBe('name')
})
