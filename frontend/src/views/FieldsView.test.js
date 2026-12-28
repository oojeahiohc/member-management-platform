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
    expect(workspace.fields).toEqual([])
})

const activeField = { id: 8, label: '비고', kind: 'text', position: 2 }
const archivedField = {
    id: 7, label: '점수', kind: 'integer', position: 1,
    options: [], required: true, visible: true, statistics: ['sum']
}

function mountFields(role = 'owner') {
    const pinia = createPinia()
    const workspace = useWorkspace(pinia)
    workspace.profile = { role }
    workspace.fields = [activeField]
    const refresh = vi.spyOn(workspace, 'refresh').mockResolvedValue()
    const wrapper = mount(FieldsView, {
        global: {
            plugins: [pinia],
            stubs: {
                Button: {
                    props: ['label', 'disabled'],
                    template: '<button :disabled="disabled">{{ label }}</button>'
                },
                Dialog: { props: ['visible'], template: '<div v-if="visible"><slot /></div>' },
                ConfirmDialog: true
            }
        }
    })
    return { wrapper, workspace, refresh }
}

async function toggleArchived(wrapper) {
    const toggle = wrapper.findAll('.action-row button')
        .find(button => ['보관된 항목 보기', '사용자 정의 항목 보기'].includes(button.text()))
    await toggle.trigger('click')
    await flushPromises()
}

it('보관된 항목을 별도로 조회하고 복원 응답의 기존 ID와 설정을 Workspace에 반영한다', async () => {
    const get = vi.spyOn(http, 'get')
        .mockResolvedValueOnce({ data: [archivedField] })
        .mockResolvedValueOnce({ data: [] })
    const patch = vi.spyOn(http, 'patch').mockResolvedValue({ data: archivedField })
    const { wrapper, workspace } = mountFields()

    await toggleArchived(wrapper)
    expect(get).toHaveBeenCalledWith('/fields/archived')
    expect(wrapper.get('.panel-heading').text()).toBe('보관된 항목')
    expect(wrapper.get('.settings-item button').text()).toBe('복원')
    expect(workspace.fields).toEqual([activeField])

    const focus = vi.spyOn(wrapper.get('.panel-heading').element, 'focus')

    await wrapper.get('.settings-item button').trigger('click')
    wrapper.getComponent(ConfirmDialog).vm.$emit('cancel')
    await flushPromises()
    expect(patch).not.toHaveBeenCalled()

    await wrapper.get('.settings-item button').trigger('click')
    wrapper.getComponent(ConfirmDialog).vm.$emit('confirm')
    await flushPromises()
    expect(patch).toHaveBeenCalledWith('/fields/7/restore')
    expect(focus).toHaveBeenCalled()
    expect(workspace.fields).toEqual([archivedField, activeField])
    expect(wrapper.find('.settings-item').exists()).toBe(false)
    expect(wrapper.get('.app-notice--success').text()).toBe('항목이 복원되었습니다.')

    await toggleArchived(wrapper)
    expect(wrapper.get('.panel-heading').text()).toBe('사용자 정의 항목')
    expect(wrapper.findAll('.settings-item')).toHaveLength(2)
    expect(wrapper.get('.settings-item button').text()).toBe('수정')
})

it('항목 복원 요청이 실패하면 기존 보관 목록과 확인 Dialog를 유지한다', async () => {
    vi.spyOn(http, 'get').mockResolvedValue({ data: [archivedField] })
    vi.spyOn(http, 'patch').mockRejectedValue({ response: { data: { detail: '항목을 찾을 수 없습니다.' } } })
    const { wrapper, workspace } = mountFields()
    await toggleArchived(wrapper)
    await wrapper.get('.settings-item button').trigger('click')
    wrapper.getComponent(ConfirmDialog).vm.$emit('confirm')
    await flushPromises()

    expect(wrapper.getComponent(ConfirmDialog).props('errorMessage')).toBe('항목을 찾을 수 없습니다.')
    expect(wrapper.getComponent(ConfirmDialog).props('busy')).toBe(false)
    expect(wrapper.get('.settings-item').text()).toContain(archivedField.label)
    expect(workspace.fields).toEqual([activeField])
})

it('항목 복원 후 목록 갱신만 실패해도 복원 상태를 유지하고 조회만 재시도한다', async () => {
    vi.spyOn(http, 'get')
        .mockResolvedValueOnce({ data: [archivedField] })
        .mockResolvedValueOnce({ data: [] })
    const patch = vi.spyOn(http, 'patch').mockResolvedValue({ data: archivedField })
    const { wrapper, workspace, refresh } = mountFields()
    await toggleArchived(wrapper)
    refresh.mockRejectedValueOnce(new Error('조회 실패'))
    await wrapper.get('.settings-item button').trigger('click')
    wrapper.getComponent(ConfirmDialog).vm.$emit('confirm')
    await flushPromises()

    expect(wrapper.findComponent(ConfirmDialog).exists()).toBe(false)
    expect(wrapper.find('.settings-item').exists()).toBe(false)
    expect(workspace.fields).toEqual([archivedField, activeField])
    expect(wrapper.get('.app-notice--warning').exists()).toBe(true)

    const addedField = { id: 9, label: '추가 항목', kind: 'text', position: 3 }
    refresh.mockImplementationOnce(async () => {
        workspace.fields = [archivedField, activeField, addedField]
    })
    await wrapper.get('.neutral-button').trigger('click')
    await flushPromises()
    expect(wrapper.find('.app-notice--warning').exists()).toBe(false)
    expect(refresh).toHaveBeenCalledTimes(3)
    expect(workspace.fields).toEqual([archivedField, activeField, addedField])
    expect(patch).toHaveBeenCalledTimes(1)
})

it('항목 보관 성공 후 목록 조회가 실패해도 활성 목록에 보관 항목을 표시하지 않는다', async () => {
    const archive = vi.spyOn(http, 'delete').mockResolvedValue({})
    const { wrapper, workspace, refresh } = mountFields()
    refresh.mockRejectedValueOnce(new Error('조회 실패'))

    await wrapper.get('.settings-item button').trigger('click')
    await wrapper.get('.dialog-destructive').trigger('click')
    wrapper.getComponent(ConfirmDialog).vm.$emit('confirm')
    await flushPromises()

    expect(archive).toHaveBeenCalledWith('/fields/8')
    expect(workspace.fields).toEqual([])
    expect(wrapper.find('.settings-item').exists()).toBe(false)
    expect(wrapper.get('.app-notice--warning').exists()).toBe(true)
})

it('보관 목록 갱신에서 권한 오류가 발생하면 이전 보관 목록을 비운다', async () => {
    vi.spyOn(http, 'get')
        .mockResolvedValueOnce({ data: [archivedField] })
        .mockRejectedValueOnce({ response: { status: 403, data: { detail: '관리자 권한이 필요합니다.' } } })
    const { wrapper } = mountFields()
    await toggleArchived(wrapper)
    expect(wrapper.get('.settings-item').text()).toContain(archivedField.label)

    await wrapper.get('.neutral-button').trigger('click')
    await flushPromises()
    expect(wrapper.find('.settings-item').exists()).toBe(false)
    expect(wrapper.get('.app-notice--error').text()).toBe('관리자 권한이 필요합니다.')
})

it('조회 전용 사용자에게는 보관 항목 목록을 표시하는 버튼이 없다', () => {
    const get = vi.spyOn(http, 'get')
    const { wrapper } = mountFields('viewer')
    expect(wrapper.find('.action-row button').exists()).toBe(false)
    expect(get).not.toHaveBeenCalled()
})
