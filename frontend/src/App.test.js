import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import PrimeVue from 'primevue/config'
import Select from 'primevue/select'
import { routeLocationKey } from 'vue-router'
import App from './App.vue'
import http from './api/http'
import { useAuthStore } from './stores/authStore'
import { useWorkspace } from './stores/workspace'

it('현재 조직 선택과 조직 목록 이동을 별도의 입력 요소로 표시한다', async () => {
    const pinia = createPinia()
    useAuthStore(pinia).setUser({ username: 'member', csrf_token: 'test-token' })
    useWorkspace(pinia).profile = { org_id: 1, organization: '러닝 모임', role: 'owner' }

    vi.spyOn(http, 'get').mockResolvedValue({ data: [
        { id: 1, name: '러닝 모임', accepted: true },
        { id: 2, name: '다른 조직', accepted: true },
        { id: 3, name: '수락 대기', accepted: false }
    ] })

    const wrapper = mount(App, {
        global: {
            plugins: [pinia, PrimeVue],
            provide: {
                [routeLocationKey]: { path: '/members', fullPath: '/members', meta: { requiresOrganization: true } }
            },
            stubs: { RouterLink: true, RouterView: true }
        }
    })
    await flushPromises()

    const select = wrapper.getComponent(Select)
    expect(select.props('options')).toEqual([
        { value: '1', label: '러닝 모임' },
        { value: '2', label: '다른 조직' }
    ])
    expect(select.props('modelValue')).toBe('1')
    expect(wrapper.get('#current-organization-label').text()).toBe('현재 조직')
    expect(wrapper.get('[role="combobox"]').attributes('aria-labelledby')).toBe('current-organization-label')

    const button = wrapper.get('.organization-switch__row button')
    expect(button.text()).toBe('조직 목록')
    expect(button.classes()).toContain('p-button-secondary')
    const replace = vi.fn()
    vi.stubGlobal('location', { replace })
    try {
        await button.trigger('click')
        expect(replace).toHaveBeenCalledWith('/spaces')
    } finally {
        vi.unstubAllGlobals()
        wrapper.unmount()
    }
})
