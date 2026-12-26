import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { getMembers, updateMemberStatus } from '../api/memberApi'


export const useMemberStore = defineStore('member', () => {

    // 1. 회원 목록 및 조회 상태
    const members = ref([])
    const activeFilter = ref(true)

    const loading = ref(false)
    const errorMessage = ref('')


    // 2. 현재 조회 조건의 회원 수
    const memberCount = computed(() => {
        return members.value.length
    })

    // 3. 활성화 상태별 회원 목록 조회
    // 활성화 상태별 회원 목록 조회
    async function loadMembers(active = activeFilter.value) {
        activeFilter.value = active

        loading.value = true
        errorMessage.value = ''

        try {
            const response = await getMembers(activeFilter.value)

            // 조회 성공 이후 목록 교체
            members.value = response.data
        } catch (error) {
            console.error(error)

            members.value = []
            errorMessage.value = '회원 목록을 불러오지 못했습니다.'
        } finally {
            loading.value = false
        }
    }

    // 4. 회원 활성화 상태 변경
    async function changeMemberStatus(id, active) {
        // 실제 삭제 없이 active 값 변경
        await updateMemberStatus(id, active)

        // 현재 조회 조건에 맞는 최신 목록 조회
        await loadMembers()
    }

    return {
        members,
        activeFilter,
        memberCount,
        loading,
        errorMessage,
        loadMembers,
        changeMemberStatus
    }
})