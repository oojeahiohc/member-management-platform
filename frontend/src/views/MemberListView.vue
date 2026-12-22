<script setup>
import { computed, onMounted, ref } from 'vue'
import { deleteMember, getMembers } from '../api/memberApi'

// 1. 반응형 상태 선언
const members = ref([])            // Server에서 응답받은 회원 목록
const loading = ref(false)         // 조회 진행 여부
const errorMessage = ref('')       // 조회 오류
const deleteErrorMessage = ref('') // 삭제 오류
const keyword = ref('')            // 이름 검색어

// 2. 회원 검색
// 이미 조회한 회원 목록을 대상으로 검색 결과 계산
const filteredMembers = computed(() => {
    const value = keyword.value.trim()

    // 검색어가 없으면 전체 회원 반환
    if (value === '') {
        return members.value
    }

    // 이름에 검색어가 포함된 회원만 반환
    return members.value.filter(member => member.name.includes(value))
})

// 3. 회원 목록 조회
async function loadMembers() {
    loading.value = true
    errorMessage.value = ''

    try {
        // 회원 목록 조회 API 호출 및 응답 데이터 저장
        const response = await getMembers()
        console.log(response.data)
        members.value = response.data
    } catch (error) {
        console.error(error)
        errorMessage.value = '회원 목록을 불러오지 못했습니다.'
    } finally {
        loading.value = false
    }
}

// 4. 회원 삭제
async function removeMember(id) {
    // 삭제 확인창에서 취소하면 함수 종료
    if (!confirm('삭제하시겠습니까?')) {
        return
    }

    deleteErrorMessage.value = ''

    try {
        // 회원 삭제 후 Server의 최신 목록 조회
        await deleteMember(id)
        await loadMembers()
    } catch (error) {
        // 삭제 오류를 별도로 관리하여 기존 회원 목록 유지
        console.error(error)
        deleteErrorMessage.value = '회원을 삭제하지 못했습니다.'
    }
}

// Component가 Mount되면 회원 목록 조회
onMounted(loadMembers)
</script>

<!-- 5. 회원 목록 Template -->
<template>
    <section aria-labelledby="member-list-title">
        <h2 id="member-list-title">회원 목록</h2>
        <!-- 검색 Input과 검색어 상태 연결 -->
        <p>
            <label for="member-search">이름 검색</label>
            <input id="member-search" v-model="keyword" type="search">
        </p>
        <!-- 삭제 오류 메시지 출력 -->
        <p v-if="deleteErrorMessage" role="alert">{{ deleteErrorMessage }}</p>
        <!-- 조회 진행 상태 및 검색 결과에 따른 조건부 렌더링 -->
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
                <!-- 검색 결과 반복 출력 -->
                <tr v-for="member in filteredMembers" :key="member.member_id">
                    <td>{{ member.member_id }}</td>
                    <td>
                        <!-- 회원 상세 화면 이동 -->
                        <RouterLink :to="'/members/' + member.member_id">{{ member.name }}</RouterLink>
                    </td>
                    <td>{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <td>
                        <!-- 회원 수정 화면 이동 -->
                        <RouterLink :to="'/members/' + member.member_id + '/edit'">수정</RouterLink>
                        <!-- 회원 번호를 삭제 함수에 전달 -->
                        <button type="button" @click="removeMember(member.member_id)">삭제</button>
                    </td>
                </tr>
            </tbody>
        </table>
    </section>
</template>