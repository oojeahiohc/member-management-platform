<script setup>
import { onMounted, ref } from 'vue'
import { deleteMember, getMembers } from '../api/memberApi'

// 1. 반응형 상태 선언
const members = ref([])             // Server에서 응답받은 회원 목록
const loading = ref(false)          // 회원 목록 조회 진행 여부
const errorMessage = ref('')        // 회원 목록 조회 오류
const deleteErrorMessage = ref('')  // 회원 삭제 오류

// 2. 회원 목록 조회
async function loadMembers() {
    loading.value = true    // 로딩 시작
    errorMessage.value = '' // 기존 조회 오류 메시지 초기화

    try {
        // 회원 목록 조회 API 호출 및 응답 대기
        const response = await getMembers()
        // 응답받은 회원 목록을 반응형 상태에 저장
        members.value = response.data
    } catch (error) {
        // 요청 실패 시 오류 출력 및 안내 메시지 설정
        console.error(error)
        errorMessage.value = '회원 목록을 불러오지 못했습니다.'
    } finally {
        // 요청 성공 여부와 관계없이 로딩 종료
        loading.value = false
    }
    // Component가 Mount되면 회원 목록 조회
    onMounted(loadMembers)

    // 3. 회원 삭제
    async function removeMember(id) {
        // 삭제 확인창에서 취소하면 함수 종료
        if (!confirm('삭제하시겠습니까?')) {
            return
        }
        deleteErrorMessage.value = ''

        try {
            // 회원 삭제 API 호출
            await deleteMember(id)
            // 삭제 완료 후 최신 회원 목록을 조회하여 화면 갱신
            await loadMembers()
        } catch (error) {
            // 삭제 오류를 별도로 관리하여 기존 회원 목록 유지
            console.error(error)
            deleteErrorMessage.value = '회원을 삭제하지 못했습니다.'
        }
    }
}
</script>
<!-- 4. 회원 목록 Template -->
<template>
    <section aria-labelledby="member-list-title">
        <h2 id="member-list-title">회원 목록</h2>

        <!-- 회원 삭제 오류 메시지 출력 -->
        <p v-if="deleteErrorMessage" role="alert">{{ deleteErrorMessage }}</p>

        <!-- 로딩, 조회 오류, 빈 목록, 조회 결과 순으로 조건부 렌더링 -->
        <p v-if="loading">회원 목록을 불러오는 중입니다.</p>
        <p v-else-if="errorMessage" role="alert">{{ errorMessage }}</p>
        <p v-else-if="members.length === 0">등록된 회원이 없습니다.</p>
        <table v-else>
            <caption>회원 목록</caption>
            <thead>
                <tr>
                    <th scope="col">번호</th>
                    <th scope="col">회원 이름</th>
                    <th scope="col">나이</th>
                    <th scope="col">성별</th>
                    <th scope="col">지역</th>
                    <th scope="col">관리</th>
                </tr>
            </thead>
            <tbody>
                <!-- Server에서 응답받은 회원 목록 반복 출력 -->
                <tr v-for="member in members" :key="member.member_id">
                    <td>{{ member.member_id }}</td>
                    <td>
                        <!-- 회원 번호를 이용하여 상세 화면으로 이동 -->
                        <RouterLink :to="'/members/' + member.member_id">{{ member.name }}</RouterLink>
                    </td>
                    <td>{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <td>
                        <!-- 회원 수정 화면으로 이동 -->
                        <RouterLink :to="'/members/' + member.member_id + '/edit'">수정</RouterLink>
                        <!-- 회원 번호를 삭제 함수에 전달 -->
                        <button type="button" @click="removeMember(member.member_id)">삭제</button>
                    </td>
                </tr>
            </tbody>
        </table>
    </section>
</template>