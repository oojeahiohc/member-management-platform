<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import MemberForm from '../components/MemberForm.vue'
import { createMember } from '../api/memberApi'

// 1. Router 및 반응형 상태 선언
const router = useRouter()
const saving = ref(false)     // 등록 요청 진행 여부
const errorMessage = ref('') // 등록 오류

// 2. 회원 등록
// MemberForm에서 submit 이벤트로 전달받은 입력값 사용
async function saveMember(form) {
    // 중복 등록 요청 방지
    if (saving.value) {
        return
    }

    saving.value = true
    errorMessage.value = ''

    try {
        // 회원 등록 API 호출
        await createMember(form)
        // 등록 성공 후 회원 목록 화면 이동
        router.push('/members')
    } catch (error) {
        console.error(error)
        errorMessage.value = '회원을 등록하지 못했습니다.'
    } finally {
        saving.value = false
    }
}
</script>
<!-- 3. 회원 등록 Template -->
<template>
    <section aria-labelledby="member-create-title">
        <h2 id="member-create-title">회원 등록</h2>
        <!-- 등록 상태의 Form 표시 및 submit 이벤트 연결 -->
        <MemberForm submit-text="등록" @submit="saveMember" />
        <!-- 저장 상태 및 오류 메시지 출력 -->
        <p v-if="saving">저장 중입니다.</p>
        <p v-if="errorMessage" role="alert">{{ errorMessage }}</p>
    </section>
</template>