<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MemberForm from '../components/MemberForm.vue'
import { getMember, updateMember } from '../api/memberApi'

// 1. Route, Router 및 반응형 상태 선언
const route = useRoute()
const router = useRouter()

const member = ref(null)     // 수정 대상 회원 객체
const loading = ref(false)   // 조회 진행 여부
const saving = ref(false)    // 수정 요청 진행 여부
const errorMessage = ref('') // 조회 및 수정 오류

// 2. 수정할 회원 정보 조회
async function loadMember() {
    loading.value = true
    errorMessage.value = ''
    try {
        // URL의 회원 번호로 기존 회원 정보 조회
        const response = await getMember(route.params.id)
        // MemberForm에 전달할 회원 객체 저장
        member.value = response.data
    } catch (error) {
        console.error(error)
        errorMessage.value = '회원 정보를 불러오지 못했습니다.'
    } finally {
        loading.value = false
    }
}

// 3. 회원 수정
async function saveMember(form) {
    // 중복 수정 요청 방지
    if (saving.value) {
        return
    }

    saving.value = true
    errorMessage.value = ''
    try {
        // 회원 번호와 변경된 Form 입력값을 API에 전달
        await updateMember(route.params.id, {
            ...form,
            extra: member.value.extra ?? {}
        })
        // 수정 성공 후 회원 상세 화면 이동
        router.push('/members/' + route.params.id)
    } catch (error) {
        console.error(error)
        errorMessage.value = '회원 정보를 수정하지 못했습니다.'
    } finally {
        saving.value = false
    }
}

// Component가 Mount되면 기존 회원 정보 조회
onMounted(loadMember)
</script>
<!-- 4. 회원 수정 Template -->
<template>
    <section aria-labelledby="member-edit-title">
        <h2 id="member-edit-title">회원 수정</h2>

        <p v-if="loading">회원 정보를 불러오는 중입니다.</p>
        <!-- 조회한 회원 정보를 Props로 전달하고 submit 이벤트 연결 -->
        <MemberForm v-else-if="member" :member="member" submit-text="수정" @submit="saveMember" />
        <!-- 수정 실패 시 기존 Form과 입력값 유지 -->
        <p v-if="errorMessage" role="alert">{{ errorMessage }}</p>
        <p v-if="saving">저장 중입니다.</p>
    </section>
</template>