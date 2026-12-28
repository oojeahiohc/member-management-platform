import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { routeLocationKey } from 'vue-router'
import http from '../api/http'
import SpacesView from './SpacesView.vue'

async function mountSpaces() {
    const wrapper = mount(SpacesView, {
        global: {
            plugins: [createPinia()],
            provide: { [routeLocationKey]: { query: {} } },
            stubs: {
                Dialog: { props: ['visible'], template: '<div v-if="visible"><slot /></div>' },
                InputText: {
                    props: ['modelValue'],
                    template: `<input :value="modelValue" @input="$emit('update:modelValue', $event.target.value)">`
                },
                Button: {
                    props: ['label', 'disabled'],
                    template: '<button :disabled="disabled">{{ label }}</button>'
                }
            }
        }
    })
    await flushPromises()
    return wrapper
}

async function mountInvitation() {
    const wrapper = await mountSpaces()
    await wrapper.get('.space-card button').trigger('click')
    await flushPromises()
    return wrapper
}

const invitation = { id: 7, name: '테스트', role: 'viewer', accepted: false }

it('조직명이 공백이면 생성 요청 없이 입력란에 오류를 연결한다', async () => {
    vi.spyOn(http, 'get').mockResolvedValue({ data: [] })
    const post = vi.spyOn(http, 'post').mockResolvedValue({})
    const wrapper = await mountSpaces()
    await wrapper.get('.page-heading button').trigger('click')
    await wrapper.get('#space-name').setValue('   ')
    await wrapper.get('form').trigger('submit')

    expect(post).not.toHaveBeenCalled()
    expect(wrapper.get('#space-name').attributes('aria-describedby')).toBe('space-error')
    expect(wrapper.get('#space-error').text()).toBe('조직명을 입력하세요.')
})

async function createSpace() {
    const wrapper = await mountSpaces()
    await wrapper.get('.page-heading button').trigger('click')
    await wrapper.get('#space-name').setValue('새 조직')
    await wrapper.get('form').trigger('submit')
    await flushPromises()
    return wrapper
}

it('조직 생성 후 목록 갱신만 실패하면 새 조직과 경고를 표시하고 조회만 재시도한다', async () => {
    const space = { id: 9, name: '새 조직' }
    const post = vi.spyOn(http, 'post').mockResolvedValue({ data: space })
    vi.spyOn(http, 'get')
        .mockResolvedValueOnce({ data: [] })
        .mockRejectedValueOnce(new Error('조회 실패'))
        .mockResolvedValueOnce({ data: [{ ...space, role: 'owner', accepted: true }] })

    const wrapper = await createSpace()
    expect(post).toHaveBeenCalledWith('/spaces', { name: space.name })
    expect(wrapper.get('.app-notice--warning').text()).toContain('조직을 생성했지만')
    expect(wrapper.get('.space-card').text()).toContain(space.name)
    expect(wrapper.get('.space-card button').text()).toBe('입장')
    expect(wrapper.find('form').exists()).toBe(false)

    await wrapper.get('.neutral-button').trigger('click')
    await flushPromises()
    expect(wrapper.find('.app-notice').exists()).toBe(false)
    expect(wrapper.findAll('.space-card')).toHaveLength(1)
    expect(post).toHaveBeenCalledTimes(1)
})

it('조직 생성 자체가 실패하면 입력값과 오류를 유지하고 조직을 추가하지 않는다', async () => {
    const get = vi.spyOn(http, 'get').mockResolvedValue({ data: [] })
    vi.spyOn(http, 'post').mockRejectedValue(new Error('생성 실패'))
    const wrapper = await createSpace()
    expect(get).toHaveBeenCalledTimes(1)
    expect(wrapper.get('#space-name').element.value).toBe('새 조직')
    expect(wrapper.get('form .app-notice--error').text()).toBe('조직을 생성하지 못했습니다.')
    expect(wrapper.find('.space-card').exists()).toBe(false)
})

it('수락 후 목록 조회만 실패하면 수락 상태를 유지하고 새로 고침을 안내한다', async () => {
    const post = vi.spyOn(http, 'post').mockResolvedValue({ data: { accepted: true } })
    vi.spyOn(http, 'get')
        .mockResolvedValueOnce({ data: [{ ...invitation }] })
        .mockRejectedValueOnce(new Error('조회 실패'))
        .mockResolvedValueOnce({ data: [{ ...invitation, accepted: true }] })

    const wrapper = await mountInvitation()
    expect(post).toHaveBeenCalledWith('/spaces/7/accept')
    expect(wrapper.get('.app-notice--warning').text()).toContain('초대를 수락했지만')
    expect(wrapper.get('.space-card button').text()).toBe('입장')

    await wrapper.get('.neutral-button').trigger('click')
    await flushPromises()
    expect(wrapper.find('.app-notice').exists()).toBe(false)
    expect(post).toHaveBeenCalledTimes(1)
})

it('수락 요청이 실패하면 오류를 표시하고 초대를 다시 수락할 수 있다', async () => {
    const get = vi.spyOn(http, 'get').mockResolvedValue({ data: [{ ...invitation }] })
    vi.spyOn(http, 'post').mockRejectedValue({ response: { data: { detail: '초대가 없습니다.' } } })

    const wrapper = await mountInvitation()
    expect(get).toHaveBeenCalledTimes(1)
    expect(wrapper.get('.app-notice--error').text()).toBe('초대가 없습니다.')
    expect(wrapper.get('.space-card button').text()).toBe('초대 수락')
    expect(wrapper.get('.space-card button').element.disabled).toBe(false)
})
