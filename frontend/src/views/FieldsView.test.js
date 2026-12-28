import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import http from '../api/http'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import { useWorkspace } from '../stores/workspace'
import FieldsView from './FieldsView.vue'

it('보관 시 저장된 항목명을 표시하고 취소 시 수정 중인 이름을 유지한다', async () => {
    const pinia = createPinia()
    const workspace = useWorkspace(pinia)
    workspace.fields = [{ id: 7, label: '소속', kind: 'text', position: 1 }]
    vi.spyOn(workspace, 'refresh').mockResolvedValue()
    const archive = vi.spyOn(http, 'delete').mockResolvedValue({})
    const wrapper = mount(FieldsView, {
        global: {
            plugins: [pinia],
            stubs: {
                Button: { template: '<button />' },
                Dialog: { props: ['visible'], template: '<div v-if="visible"><slot /></div>' },
                ConfirmDialog: true
            }
        }
    })

    await wrapper.get('.settings-item button').trigger('click')
    await wrapper.get('#field-label').setValue('수정 중')
    await wrapper.get('.dialog-destructive').trigger('click')
    const confirm = wrapper.getComponent(ConfirmDialog)
    expect(confirm.props('message')).toBe('소속 항목을 보관하시겠습니까?')

    confirm.vm.$emit('cancel')
    await flushPromises()
    expect(archive).not.toHaveBeenCalled()
    expect(wrapper.get('#field-label').element.value).toBe('수정 중')

    await wrapper.get('.dialog-destructive').trigger('click')
    wrapper.getComponent(ConfirmDialog).vm.$emit('confirm')
    await flushPromises()
    expect(archive).toHaveBeenCalledWith('/fields/7')
})
