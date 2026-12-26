<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import MemberForm from '../components/MemberForm.vue'
import { createMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Router 및 Workspace Store
const router = useRouter()
const workspace = useWorkspace()

const saving = ref(false)
const errorMessage = ref('')

// 2. 회원 등록
async function saveMember(form) {
    if (saving.value) return

    saving.value = true
    errorMessage.value = ''

    try {
        // 기본 입력값과 extra를 함께 전달
        await createMember(form)
        router.push('/members')
    } catch (error) {
        const detail = error.response?.data?.detail
        errorMessage.value = typeof detail === 'string'
            ? detail
            : '입력한 회원 정보를 확인하세요.'
    } finally {
        saving.value = false
    }
}
</script>

<template>
    <section aria-labelledby="member-create-title">
        <h2 id="member-create-title">회원 등록</h2>
        <!-- 현재 조직의 사용자 정의 항목 전달 -->
        <MemberForm :fields="workspace.fields" :saving="saving" submit-text="등록" @submit="saveMember" />
        <p v-if="errorMessage" role="alert">
            {{ errorMessage }}
        </p>
    </section>
</template>