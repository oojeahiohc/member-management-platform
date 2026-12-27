import { describe, expect, it } from 'vitest'
import { availableStatistics, calculateStatistics } from './fieldStatistics'

describe('항목별 통계', () => {
    it('자료형에 맞는 통계 방식만 제공한다', () => {
        expect(availableStatistics('text')).toEqual(['count'])
        expect(availableStatistics('date')).toEqual(['count'])
        expect(availableStatistics('choice')).toEqual(['count', 'distribution'])
        expect(availableStatistics('decimal')).toEqual(['count', 'sum', 'average', 'min', 'max'])
        expect(availableStatistics('integer')).toEqual(availableStatistics('decimal'))
    })

    it('숫자 0은 포함하고 미입력 값은 제외한다', () => {
        const members = [
            { extra: { 7: 0 } },
            { extra: { 7: 24.56 } },
            { extra: {} },
            { extra: { 7: null } },
            { extra: { 7: '' } }
        ]

        const result = calculateStatistics(members, { id: 7, kind: 'decimal' })

        expect(result.entered).toBe(2)
        expect(result.missing).toBe(3)
        expect(result.sum).toBeCloseTo(24.56)
        expect(result.average).toBeCloseTo(12.28)
        expect(result.min).toBe(0)
        expect(result.max).toBeCloseTo(24.56)
    })

    it('입력값이 없으면 숫자 통계는 null을 반환한다', () => {
        const result = calculateStatistics([{ extra: {} }], { id: 7, kind: 'decimal' })

        expect(result.entered).toBe(0)
        expect(result.missing).toBe(1)
        expect(result.sum).toBeNull()
        expect(result.average).toBeNull()
        expect(result.min).toBeNull()
        expect(result.max).toBeNull()
    })

    it('선택지별 회원 수와 0명인 선택지를 구분한다', () => {
        const members = [
            { extra: { 8: 'A팀' } },
            { extra: { 8: 'A팀' } },
            { extra: { 8: 'B팀' } },
            { extra: {} }
        ]

        const result = calculateStatistics(members, {
            id: 8,
            kind: 'choice',
            options: ['A팀', 'B팀', 'C팀']
        })

        expect(result.entered).toBe(3)
        expect(result.missing).toBe(1)
        expect(result.distribution).toEqual([
            { option: 'A팀', count: 2 },
            { option: 'B팀', count: 1 },
            { option: 'C팀', count: 0 }
        ])
    })
})
