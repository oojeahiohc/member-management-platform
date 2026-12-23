import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'

import MemberForm from './MemberForm.vue'

describe('MemberForm', () => {

    // 1. 회원 등록 테스트
    it('입력한 회원 정보를 submit한다', async () => {
        const wrapper = mount(MemberForm)

        // 회원 정보 입력
        await wrapper.get('#member-name').setValue('홍길동')
        await wrapper.get('#member-age').setValue('28')
        await wrapper.get('#member-gender').setValue('남성')
        await wrapper.get('#member-region').setValue('대구')

        // Form의 DOM Submit Event 발생
        await wrapper.get('form').trigger('submit')

        // Component의 submit Event 발생 여부 확인
        expect(wrapper.emitted('submit')).toBeTruthy()

        // 부모 Component에 전달한 회원 정보 확인
        // v-model.number에 의해 나이는 숫자로 전달됨
        expect(wrapper.emitted('submit')[0][0]).toEqual({
            name: '홍길동',
            age: 28,
            gender: '남성',
            region: '대구'
        })
    })

    // 2. 회원 수정 테스트
    it('수정 회원 정보를 표시한다', () => {
        // 기존 회원 정보를 Props로 전달
        const wrapper = mount(MemberForm, {
            props: {
                member: {
                    member_id: 2,
                    name: '김철수',
                    age: 31,
                    gender: '남성',
                    region: '대전'
                }
            }
        })

        // 기존 회원 이름이 입력창에 표시되는지 확인
        expect(wrapper.get('#member-name').element.value).toBe('김철수')
    })
})