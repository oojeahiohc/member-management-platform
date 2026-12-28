<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import MemberForm from '../components/MemberForm.vue'
import AppNotice from '../components/AppNotice.vue'
import { createMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Router 및 상태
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
    <section class="page-layout" aria-labelledby="member-create-title">
        <h1 id="member-create-title" class="page-title">회원 등록</h1>

        <MemberForm :fields="workspace.fields" :saving="saving" submit-text="등록"
            @submit="saveMember" @cancel="router.push('/members')" />

        <AppNotice :message="errorMessage" severity="error" />
    </section>
</template>
