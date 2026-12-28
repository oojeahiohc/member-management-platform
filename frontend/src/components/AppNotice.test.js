import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import AppNotice from './AppNotice.vue'

describe('AppNotice', () => {
    it('성공 메시지를 표시한다', () => {
        const wrapper = mount(AppNotice, {
            props: {
                message: '저장되었습니다.',
                severity: 'success'
            }
        })

        expect(wrapper.text()).toContain('저장되었습니다.')
        expect(wrapper.classes()).toContain('app-notice--success')
        expect(wrapper.attributes('role')).toBe('status')
    })

    it('오류 메시지를 alert로 표시한다', () => {
        const wrapper = mount(AppNotice, {
            props: {
                message: '요청을 처리하지 못했습니다.',
                severity: 'error'
            }
        })

        expect(wrapper.attributes('role')).toBe('alert')
    })

    it('메시지가 없으면 표시하지 않는다', () => {
        const wrapper = mount(AppNotice)

        expect(wrapper.find('p').exists()).toBe(false)
    })
})
