<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getMember } from '../api/memberApi'

// 1. 현재 Route 및 반응형 상태 선언
const route = useRoute()
const member = ref(null)     // Server에서 응답받은 회원 객체
const loading = ref(false)   // 회원 상세 조회 진행 여부
const errorMessage = ref('') // 조회 오류 메시지

// 2. 회원 상세 조회
async function loadMember() {
    loading.value = true
    errorMessage.value = ''

    try {
        // URL의 회원 번호를 이용하여 상세 조회 API 호출
        const response = await getMember(route.params.id)
        // 응답받은 회원 객체를 반응형 상태에 저장
        member.value = response.data
    } catch (error) {
        console.error(error)
        errorMessage.value = '회원 정보를 불러오지 못했습니다.'
    } finally {
        loading.value = false
    }
}

// Component가 Mount되면 회원 상세 조회
onMounted(loadMember)
</script>
<!-- 3. 회원 상세 Template -->
<template>
    <article>
        <h2>회원 상세</h2>
        <!-- 로딩, 오류, 조회 결과에 따른 조건부 렌더링 -->
        <p v-if="loading">회원 정보를 불러오는 중입니다.</p>
        <p v-else-if="errorMessage" role="alert">{{ errorMessage }}</p>
        <dl v-else-if="member">
            <dt>번호</dt>
            <dd>{{ member.member_id }}</dd>
            <dt>회원 이름</dt>
            <dd>{{ member.name }}</dd>
            <dt>나이</dt>
            <dd>{{ member.age }}</dd>
            <dt>성별</dt>
            <dd>{{ member.gender }}</dd>
            <dt>지역</dt>
            <dd>{{ member.region }}</dd>
        </dl>
        <!-- 조회한 회원의 수정 화면으로 이동 -->
        <RouterLink v-if="member" :to="'/members/' + member.member_id + '/edit'">수정</RouterLink>
        <!-- 회원 목록 화면으로 이동 -->
        <RouterLink to="/members">목록</RouterLink>
    </article>
</template>
