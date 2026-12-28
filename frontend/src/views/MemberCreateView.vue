<script setup>
import { useRouter } from 'vue-router'
import MemberForm from '../components/MemberForm.vue'
import AppNotice from '../components/AppNotice.vue'
import { createMember } from '../api/memberApi'
import { useMemberSave } from '../composables/useMemberSave'
import { useWorkspace } from '../stores/workspace'

// 1. Router 및 상태
const router = useRouter()
const workspace = useWorkspace()

// 2. 회원 등록
const { saving, errorMessage, saveMember } = useMemberSave(createMember, '/members')
</script>

<template>
    <section class="page-layout" aria-labelledby="member-create-title">
        <h1 id="member-create-title" class="page-title">회원 등록</h1>

        <MemberForm :fields="workspace.fields" :saving="saving" submit-text="등록"
            @submit="saveMember" @cancel="router.push('/members')" />

        <AppNotice :message="errorMessage" severity="error" />
    </section>
</template>
