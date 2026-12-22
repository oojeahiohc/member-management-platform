import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { deleteMember, getMembers } from '../api/memberApi'

// Setup Store 방식으로 회원 Store 정의
export const useMemberStore = defineStore('member', () => {

    // 1. State: 공유 상태 선언
    const members = ref([])         // 전체 회원 목록
    const loading = ref(false)      // 목록 조회 진행 여부
    const errorMessage = ref('')    // 목록 조회 오류

    // 2. Getter: 전체 회원 수 계산
    const memberCount = computed(() => {
        return members.value.length
    })

    // 3. Action: 회원 목록 조회
    async function loadMembers() {
        loading.value = true
        errorMessage.value = ''

        try {
            // 회원 목록 조회 API 호출
            const response = await getMembers()

            // 응답 데이터를 Store의 공유 상태에 저장
            members.value = response.data
        } catch (error) {
            // 목록 조회 오류는 Store에서 처리
            console.error(error)
            errorMessage.value = '회원 목록을 불러오지 못했습니다.'
        } finally {
            loading.value = false
        }
    }

    // 4. Action: 회원 삭제
    async function removeMember(id) {
        // 회원 삭제 후 Server의 최신 목록 조회
        // 삭제 요청 실패 시 호출한 View에서 오류 처리
        await deleteMember(id)
        await loadMembers()
    }

    // 5. 외부에서 사용할 State, Getter, Action 반환
    return {
        members,
        memberCount,
        loading,
        errorMessage,
        loadMembers,
        removeMember
    }
})