// 1. 통계 항목 이름과 자료형별 허용 통계
export const statisticLabels = {
    count: '입력 · 미입력 인원',
    sum: '합계',
    average: '평균',
    min: '최솟값',
    max: '최댓값',
    distribution: '선택지별 인원'
}

const statisticsByKind = {
    text: ['count'],
    integer: ['count', 'sum', 'average', 'min', 'max'],
    decimal: ['count', 'sum', 'average', 'min', 'max'],
    choice: ['count', 'distribution'],
    date: ['count']
}

export function availableStatistics(kind) {
    return statisticsByKind[kind] ?? []
}

// 2. 사용자 정의 항목의 통계 계산
export function calculateStatistics(members, field) {
    const values = members
        .map(member => member.extra?.[field.id])
        .filter(value => value != null && value !== '')

    const numbers = ['integer', 'decimal'].includes(field.kind)
        ? values.filter(value => typeof value === 'number' && Number.isFinite(value))
        : []

    // 미입력과 숫자 0을 구분하고 빈 배열의 평균 계산 방지
    const sum = numbers.length ? numbers.reduce((total, value) => total + value, 0) : null

    return {
        entered: values.length,
        missing: members.length - values.length,
        sum,
        average: numbers.length ? sum / numbers.length : null,
        min: numbers.length ? numbers.reduce((a, b) => Math.min(a, b)) : null,
        max: numbers.length ? numbers.reduce((a, b) => Math.max(a, b)) : null,
        distribution: field.kind === 'choice'
            ? field.options.map(option => ({
                option,
                count: values.filter(value => value === option).length
            }))
            : []
    }
}
