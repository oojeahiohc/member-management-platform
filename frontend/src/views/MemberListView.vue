<script setup>
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useMemberStore } from '../stores/memberStore'
import BasePanel from '../components/BasePanel.vue'
import ConfirmModal from '../components/ConfirmModal.vue'
import { useWorkspace } from '../stores/workspace'

// 1. Store 및 Local State 선언
const store = useMemberStore()

// Store의 State와 Getter를 반응성을 유지하면서 가져오기
const { members, memberCount, loading, errorMessage } = storeToRefs(store)

const keyword = ref('')             // 검색어
const deleteErrorMessage = ref('')  // 비활성화 오류

const deleteTarget = ref(null)  // 비활성화 대상 회원 객체
const deleting = ref(false)     // 비활성화 요청 진행 여부
const workspace = useWorkspace()

// 2. 회원 검색
const filteredMembers = computed(() => {
    const value = keyword.value.trim()

    if (value === '') {
        return members.value
    }

    return members.value.filter(member => member.name.includes(value))
})

// 3. 회원 비활성화
async function removeMember() {
    // 비활성화 대상이 없거나 비활성화 요청이 진행 중이면 함수 종료
    if (!deleteTarget.value || deleting.value) {
        return
    }

    // 비활성화 대상을 초기화하기 전에 회원 번호를 별도로 저장
    const id = deleteTarget.value.member_id

    deleteTarget.value = null     // Modal 닫기
    deleteErrorMessage.value = '' // 기존 비활성화 오류 초기화
    deleting.value = true         // 비활성화 요청 시작

    try {
        // Store에서 회원 비활성화 및 최신 목록 조회
        await store.removeMember(id)
    } catch (error) {
        console.error(error)
        deleteErrorMessage.value = '회원을 비활성화하지 못했습니다.'
    } finally {
        // 요청 성공 여부와 관계없이 비활성화 상태 초기화
        deleting.value = false
    }
}

// 4. Lifecycle 처리
onMounted(store.loadMembers)
</script>

<!-- 5. 회원 목록 Template -->
<template>
    <BasePanel aria-labelledby="member-list-title">
        <!-- header Slot: 회원 목록 제목 -->
        <template #header>
            <h2 id="member-list-title">회원 목록</h2>
        </template>
        <!-- 기본 Slot: 검색 Input 및 회원 목록 -->
        <p>
            <label for="member-search">이름 검색</label>
            <input id="member-search" v-model="keyword" type="search">
        </p>
        <!-- 비활성화 실패 시 기존 회원 목록 유지 및 오류 출력 -->
        <p v-if="deleteErrorMessage" role="alert">{{ deleteErrorMessage }}</p>
        <!-- 조회 상태와 검색 결과에 따른 조건부 렌더링 -->
        <p v-if="loading">회원 목록을 불러오는 중입니다.</p>
        <p v-else-if="errorMessage" role="alert">{{ errorMessage }}</p>
        <p v-else-if="members.length === 0">등록된 회원이 없습니다.</p>
        <p v-else-if="filteredMembers.length === 0">검색 결과가 없습니다.</p>
        <table v-else>
            <caption>회원 목록</caption>
            <thead>
                <tr>
                    <th scope="col">번호</th>
                    <th scope="col">이름</th>
                    <th scope="col">나이</th>
                    <th scope="col">성별</th>
                    <th scope="col">지역</th>
                    <th v-if="workspace.owner" scope="col">관리</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="member in filteredMembers" :key="member.member_id">
                    <td>{{ member.member_id }}</td>
                    <td>
                        <RouterLink :to="'/members/' + member.member_id">{{ member.name }}</RouterLink>
                    </td>
                    <td>{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <td v-if="workspace.owner">
                        <RouterLink :to="'/members/' + member.member_id + '/edit'">
                            수정
                        </RouterLink>
                        <button type="button" :disabled="deleting" @click="deleteTarget = member">
                            비활성화
                        </button>
                    </td>
                </tr>
            </tbody>
        </table>
        <!-- footer Slot: 검색 결과와 관계없이 전체 회원 수 출력 -->
        <template #footer>
            <p v-if="!loading && !errorMessage">전체 회원 {{ memberCount }}명</p>
        </template>
    </BasePanel>
    <!-- 6. 비활성화 확인 Modal 연결 -->
    <!-- 비활성화 대상이 있으면 Modal 표시, null이면 Unmount -->
    <!-- 취소 시 선택 해제, 확인 시에만 비활성화 API 호출 -->
    <ConfirmModal v-if="workspace.owner && deleteTarget" :member-name="deleteTarget.name" @cancel="deleteTarget = null"
        @confirm="removeMember" />
</template>