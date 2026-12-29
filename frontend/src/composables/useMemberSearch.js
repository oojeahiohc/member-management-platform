import { computed, ref, watch } from 'vue'

const basicFields = ['member_no', 'name', 'registered_date']

function isMissing(value) {
    return value == null || value === ''
}

export function useMemberSearch(members, columns) {

    // 1. 검색 및 정렬 상태
    const keyword = ref('')
    const selected = ref('member_no')
    const descending = ref(true)
    const missingOnly = ref(false)

    // 2. Pagination 상태
    const page = ref(1)
    const size = 10

    // 3. 선택한 검색 기준의 입력값 조회
    function read(member) {
        return basicFields.includes(selected.value)
            ? member[selected.value]
            : member.extra?.[selected.value]
    }

    // 4. 회원 정렬 비교 함수
    function compare(a, b) {
        const x = read(a)
        const y = read(b)
        const missingX = isMissing(x)
        const missingY = isMissing(y)

        // 미입력 값은 정렬 방향과 관계없이 마지막에 배치
        if (missingX || missingY) {
            return Number(missingX) - Number(missingY)
        }

        // 숫자는 수치로 비교하고 문자열은 문자 순서로 비교
        const result = typeof x === 'number' && typeof y === 'number'
            ? x - y
            : String(x).localeCompare(String(y), 'ko', { numeric: true })

        // 내림차순이면 비교 결과의 부호 반전
        return descending.value ? -result : result
    }

    // 5. 전체 조회 목록에서 검색 및 정렬
    const matches = computed(() => {
        const term = keyword.value.trim().toLowerCase()

        return members.value.filter(member => {
            const value = read(member)
            return missingOnly.value
                ? isMissing(value)
                : String(value ?? '').toLowerCase().includes(term)
        }).sort(compare)
    })

    // 6. 전체 페이지 수 계산
    const pages = computed(() => {
        return Math.max(1, Math.ceil(matches.value.length / size))
    })

    // 7. 현재 페이지에 해당하는 회원 반환
    const pagedMembers = computed(() => {
        const start = (page.value - 1) * size

        return matches.value.slice(start, start + size)
    })

    // 8. 검색 조건 및 정렬 방향 변경 시 첫 페이지로 이동
    watch([keyword, selected, descending, missingOnly], () => {
        page.value = 1
    })

    // 9. 전체 페이지 수가 줄어들면 유효한 페이지로 이동
    watch(pages, count => {
        page.value = Math.min(page.value, count)
    })

    // 10. 검색 기준으로 사용하던 항목이 숨겨지거나 보관된 경우
    watch(columns, list => {
        if (
            !basicFields.includes(selected.value) &&
            !list.some(field => String(field.id) === selected.value)
        ) {
            selected.value = 'name'
        }
    })

    return {
        keyword,
        selected,
        descending,
        missingOnly,
        page,
        matches,
        pages,
        pagedMembers
    }
}
