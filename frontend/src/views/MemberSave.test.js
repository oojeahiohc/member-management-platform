import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { routeLocationKey, routerKey } from 'vue-router'
import * as memberApi from '../api/memberApi'
import MemberForm from '../components/MemberForm.vue'
import MemberCreateView from './MemberCreateView.vue'
import MemberEditView from './MemberEditView.vue'

async function mountView(view, push, go = vi.fn()) {
    vi.spyOn(memberApi, 'getMember').mockResolvedValue({ data: { member_id: 7, version: 'a'.repeat(64) } })
    const wrapper = mount(view, {
        global: {
            plugins: [createPinia()],
            provide: {
                [routerKey]: { push, go },
                [routeLocationKey]: { params: { id: '7' } }
            },
            stubs: {
                MemberForm: true,
                Button: { props: ['label'], template: '<button>{{ label }}</button>' }
            }
        }
    })
    await flushPromises()
    return wrapper
}

it.each([
    ['등록', MemberCreateView, 'createMember', '/members'],
    ['수정', MemberEditView, 'updateMember', '/members/7']
])('회원 %s 후 화면 이동이 끝날 때까지 중복 제출을 차단한다', async (_, view, method, path) => {
    const save = vi.spyOn(memberApi, method).mockResolvedValue({})
    const navigation = Promise.withResolvers()
    const push = vi.fn(() => navigation.promise)
    const wrapper = await mountView(view, push)
    const form = wrapper.getComponent(MemberForm)

    form.vm.$emit('submit', {})
    await flushPromises()
    expect(push).toHaveBeenCalledWith(path)
    expect(form.props('saving')).toBe(true)

    form.vm.$emit('submit', {})
    await flushPromises()
    expect(save).toHaveBeenCalledTimes(1)
    navigation.resolve()
    await flushPromises()
    expect(form.props('saving')).toBe(false)
})

it('저장 실패 시 오류를 표시하고 재시도를 허용한다', async () => {
    const push = vi.fn()
    const save = vi.spyOn(memberApi, 'createMember')
        .mockRejectedValueOnce({ response: { data: { detail: '이름을 확인하세요.' } } })
        .mockResolvedValueOnce({})
    const wrapper = await mountView(MemberCreateView, push)
    const form = wrapper.getComponent(MemberForm)

    form.vm.$emit('submit', {})
    await flushPromises()
    expect(wrapper.text()).toContain('이름을 확인하세요.')
    expect(form.props('saving')).toBe(false)
    expect(push).not.toHaveBeenCalled()

    form.vm.$emit('submit', {})
    await flushPromises()
    expect(save).toHaveBeenCalledTimes(2)
    expect(push).toHaveBeenCalledWith('/members')
})

it('저장 후 이동이 중단되면 저장 완료 사실을 알린다', async () => {
    vi.spyOn(memberApi, 'createMember').mockResolvedValue({})
    const wrapper = await mountView(MemberCreateView, async () => new Error('이동 중단'))
    wrapper.getComponent(MemberForm).vm.$emit('submit', {})
    await flushPromises()
    expect(wrapper.text()).toContain('저장되었지만')
})

it('조회한 버전을 전송하고 수정 충돌 시 직접 다시 불러올 때까지 폼을 유지한다', async () => {
    const push = vi.fn()
    const go = vi.fn()
    const update = vi.spyOn(memberApi, 'updateMember').mockRejectedValue({
        response: { status: 409, data: { detail: '회원 정보가 변경되었습니다.' } }
    })
    const wrapper = await mountView(MemberEditView, push, go)
    const form = wrapper.getComponent(MemberForm)
    const draft = { name: '수정 중', extra: { 1: 0 } }

    form.vm.$emit('submit', draft)
    await flushPromises()
    expect(update).toHaveBeenCalledWith('7', { ...draft, version: 'a'.repeat(64) })
    expect(wrapper.getComponent(MemberForm).vm).toBe(form.vm)
    expect(wrapper.text()).toContain('회원 정보가 변경되었습니다.')
    expect(wrapper.text()).toContain('현재 입력한 내용이 사라집니다')
    expect(push).not.toHaveBeenCalled()
    expect(go).not.toHaveBeenCalled()

    await wrapper.get('button').trigger('click')
    expect(go).toHaveBeenCalledWith(0)
    expect(update).toHaveBeenCalledTimes(1)
})
