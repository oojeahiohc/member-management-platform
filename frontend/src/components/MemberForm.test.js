import { describe, expect, it } from 'vitest'
import { mount as mountComponent } from '@vue/test-utils'
import PrimeVue from 'primevue/config'

import MemberForm from './MemberForm.vue'

function mount(component, options = {}) {
    return mountComponent(component, {
        ...options,
        global: {
            ...options.global,
            plugins: [PrimeVue]
        }
    })
}

describe('MemberForm', () => {
    it('공백인 회원 이름의 오류를 입력란과 연결하고 다시 입력하면 해제한다', async () => {
        const wrapper = mount(MemberForm)
        const input = wrapper.get('#member-name')
        await input.setValue('   ')
        await wrapper.get('form').trigger('submit')

        expect(wrapper.emitted('submit')).toBeUndefined()
        expect(input.attributes('aria-invalid')).toBe('true')
        expect(input.attributes('aria-describedby')).toBe(wrapper.get('[role="alert"]').attributes('id'))

        await input.setValue('홍길동')
        expect(input.attributes('aria-describedby')).toBeUndefined()
        expect(wrapper.find('[role="alert"]').exists()).toBe(false)
    })

    // 1. 사용자 정의 항목이 없는 회원 등록 테스트
    it('입력한 회원 정보를 submit한다', async () => {
        const wrapper = mount(MemberForm)

        expect(wrapper.find('#member-registered-date').exists()).toBe(false)
        expect(wrapper.findAll('#member-region option').map(option => option.element.value)).toEqual([
            '서울', '부산', '대구', '인천', '대전', '울산', '세종',
            '경기', '충청', '경상', '강원', '전라', '제주'
        ])
        await wrapper.get('#member-name').setValue('홍길동')
        await wrapper.get('#member-age').setValue('28')
        await wrapper.get('#member-gender').setValue('남성')
        await wrapper.get('#member-region').setValue('제주')

        await wrapper.get('form').trigger('submit')

        expect(wrapper.emitted('submit')[0][0]).toEqual({
            name: '홍길동',
            age: 28,
            gender: '남성',
            region: '제주',
            extra: {}
        })
    })

    // 2. 기존 회원 정보 표시 테스트
    it('수정 회원 정보 및 변경할 수 없는 등록일을 표시한다', async () => {

        const wrapper = mount(MemberForm, {
            props: {
                member: {
                    member_id: 2,
                    name: '김철수',
                    age: 31,
                    gender: '남성',
                    region: '전라',
                    registered_date: '2026-03-15'
                }
            }
        })

        expect(
            wrapper.get('#member-name').element.value
        ).toBe('김철수')
        expect(wrapper.get('#member-region').element.value).toBe('전라')
        expect(wrapper.get('#member-age').element.value).toBe('31')
        expect(wrapper.get('#member-age-help').text()).toContain('매년 1월 1일')
        expect(wrapper.get('#member-registered-date').element.value).toBe('2026-03-15')
        expect(wrapper.get('#member-registered-date').element.disabled).toBe(true)
        await wrapper.get('form').trigger('submit')
        expect(wrapper.emitted('submit')[0][0]).not.toHaveProperty('registered_date')
    })

    // 3. 사용자 정의 항목 및 숫자 0 저장 테스트
    it('사용자 정의 항목과 숫자 0을 submit한다', async () => {
        const wrapper = mount(MemberForm, {
            props: {
                fields: [
                    {
                        id: 7,
                        label: 'PPD',
                        kind: 'decimal',
                        required: true
                    },
                    {
                        id: 8,
                        label: 'MPR',
                        kind: 'decimal',
                        required: false,
                        visible: false
                    }
                ]
            }
        })

        await wrapper.get('#member-name').setValue('홍길동')
        await wrapper.get('#member-age').setValue('28')

        await wrapper.get('#extra-7').setValue('24.56')
        await wrapper.get('#extra-8').setValue('0')

        await wrapper.get('form').trigger('submit')

        expect(wrapper.emitted('submit')[0][0].extra).toEqual({
            '7': 24.56,
            '8': 0
        })
    })

    // 4. 기존 회원 원본 데이터 보존 테스트
    it('사용자 정의 항목을 수정해도 원본을 변경하지 않는다', async () => {
        const member = {
            name: '홍길동',
            age: 28,
            gender: '남성',
            region: '대구',
            extra: {
                '7': 24.56,
                '8': 2.35
            }
        }

        const wrapper = mount(MemberForm, {
            props: {
                member,
                fields: [
                    {
                        id: 7,
                        label: 'PPD',
                        kind: 'decimal'
                    }
                ]
            }
        })

        await wrapper.get('#extra-7').setValue('30.5')

        await wrapper.get('form').trigger('submit')

        // 원본 입력값 유지
        expect(member.extra['7']).toBe(24.56)

        // 현재 사용하는 항목과 수정된 입력값만 전달
        expect(wrapper.emitted('submit')[0][0].extra).toEqual({
            '7': 30.5
        })
    })
})
