import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import ConfirmDialog from './ConfirmDialog.vue'

// PrimeVue의 내부 구현 대신 공통 Component의 Event 처리 검증
function mountDialog(busy = false) {
    return mount(ConfirmDialog, {
        props: {
            title: '회원 비활성화',
            message: '홍길동 회원을 비활성화하시겠습니까?',
            confirmText: '비활성화',
            busy
        },
        global: {
            stubs: {
                Dialog: {
                    template: '<div><slot /></div>'
                },
                Button: {
                    props: ['label', 'disabled'],
                    template: '<button :disabled="disabled">{{ label }}</button>'
                }
            }
        }
    })
}

describe('ConfirmDialog', () => {
    it('확인 창을 제거하면 열기 버튼으로 초점을 돌려준다', () => {
        const trigger = document.createElement('button')
        document.body.append(trigger)
        try {
            trigger.focus()
            const wrapper = mountDialog()
            trigger.blur()
            wrapper.unmount()
            expect(document.activeElement).toBe(trigger)
        } finally {
            trigger.remove()
        }
    })

    it('확인 Button을 누르면 confirm Event를 전달한다', async () => {
        const wrapper = mountDialog()

        await wrapper.findAll('button')[1].trigger('click')

        expect(wrapper.emitted('confirm')).toHaveLength(1)
    })

    it('취소 Button을 누르면 cancel Event를 전달한다', async () => {
        const wrapper = mountDialog()

        await wrapper.findAll('button')[0].trigger('click')

        expect(wrapper.emitted('cancel')).toHaveLength(1)
    })

    it('요청 진행 중에는 Button을 비활성화한다', () => {
        const wrapper = mountDialog(true)

        expect(
            wrapper.findAll('button').every(button => button.element.disabled)
        ).toBe(true)
    })
})
