import { expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import MemberTable from './MemberTable.vue'

it('조직별 회원 번호와 등록일을 표시하고 회원 식별에는 기존 ID를 사용한다', () => {
    const wrapper = mount(MemberTable, {
        props: {
            members: [{ member_id: 6, member_no: 1, name: '이영희', age: 31,
                gender: '여성', region: '대구', registered_date: '2026-03-15', active: true, extra: {} }],
            columns: [],
            owner: true
        },
        global: {
            stubs: {
                RouterLink: { props: ['to'], template: '<a :href="to"><slot /></a>' }
            }
        }
    })

    expect(wrapper.get('tbody tr td').text()).toBe('1')
    expect(wrapper.findAll('thead th').map(header => header.text())).toContain('등록일')
    expect(wrapper.findAll('tbody tr td').map(cell => cell.text())).toContain('2026-03-15')
    expect(wrapper.get('tbody a').attributes('href')).toBe('/members/6')
    expect(wrapper.get('[aria-label="이영희 회원 1번 수정"]').attributes('href')).toBe('/members/6/edit')
    expect(wrapper.get('[aria-label="이영희 회원 1번 비활성화"]').exists()).toBe(true)
})
