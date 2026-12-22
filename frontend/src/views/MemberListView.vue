<script setup>
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { useMemberStore } from '../stores/memberStore'

// 1. Store 가져오기
const store = useMemberStore()

// Store의 State를 반응성을 유지하면서 가져오기
const { members, loading, errorMessage } = storeToRefs(store)

// 2. Local State 선언
// 현재 화면에서만 사용하는 검색어와 삭제 오류
const keyword = ref('')
const deleteErrorMessage = ref('')

// 3. 회원 검색
// Store에서 가져온 회원 목록을 대상으로 검색 결과 계산
const filteredMembers = computed(() => {
    const value = keyword.value.trim()

    // 검색어가 없으면 전체 회원 목록 반환
    if (value === '') {
        return members.value
    }

    // 이름에 검색어가 포함된 회원만 반환
    return members.value.filter(member => member.name.includes(value))
})

// 4. 회원 삭제
async function removeMember(id) {
    // 삭제 여부는 View에서 확인
    if (!confirm('삭제하시겠습니까?')) {
        return
    }

    deleteErrorMessage.value = ''

    try {
        // 실제 회원 삭제 및 목록 재조회는 Store에서 처리
        await store.removeMember(id)
    } catch (error) {
        // 삭제 요청 실패 시 기존 목록 유지 및 오류 메시지 출력
        console.error(error)
        deleteErrorMessage.value = '회원을 삭제하지 못했습니다.'
    }
}

// 5. Lifecycle 처리
// Component가 Mount되면 Store의 회원 목록 조회 Action 실행
onMounted(store.loadMembers)
</script>

<!-- 6. 회원 목록 Template -->
<template>
    <section aria-labelledby="member-list-title">
        <h2 id="member-list-title">회원 목록</h2>
        <!-- 검색 Input과 Local State 연결 -->
        <p>
            <label for="member-search">이름 검색</label>
            <input id="member-search" v-model="keyword" type="search">
        </p>
        <!-- View에서 관리하는 삭제 오류 메시지 -->
        <p v-if="deleteErrorMessage" role="alert">{{ deleteErrorMessage }}</p>
        <!-- Store의 상태 및 검색 결과에 따른 조건부 렌더링 -->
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
                    <th scope="col">관리</th>
                </tr>
            </thead>
            <tbody>
                <!-- Store에서 가져온 회원 목록의 검색 결과 반복 출력 -->
                <tr v-for="member in filteredMembers" :key="member.member_id">
                    <td>{{ member.member_id }}</td>
                    <td>
                        <RouterLink :to="'/members/' + member.member_id">{{ member.name }}</RouterLink>
                    </td>
                    <td>{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <td>
                        <RouterLink :to="'/members/' + member.member_id + '/edit'">수정</RouterLink>
                        <!-- View의 삭제 처리 함수 연결 -->
                        <button type="button" @click="removeMember(member.member_id)">삭제</button>
                    </td>
                </tr>
            </tbody>
        </table>
    </section>
</template>