<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import Button from 'primevue/button'
import MemberForm from '../components/MemberForm.vue'
import AppNotice from '../components/AppNotice.vue'
import { getMember, updateMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Router 및 상태
const route = useRoute()
const router = useRouter()
const workspace = useWorkspace()

const member = ref(null)
const loading = ref(true)
const saving = ref(false)
const notFound = ref(false)
const errorMessage = ref('')

// 2. 기존 회원 정보 조회
async function loadMember() {
    loading.value = true
    member.value = null
    notFound.value = false
    errorMessage.value = ''

    try {
        const response = await getMember(route.params.id)
        member.value = response.data
    } catch (error) {
        if (error.response?.status === 404) {
            notFound.value = true
        } else {
            errorMessage.value = '회원 정보를 불러오지 못했습니다.'
        }
    } finally {
        loading.value = false
    }
}

// 3. 회원 수정
async function saveMember(form) {
    if (saving.value) return

    saving.value = true
    errorMessage.value = ''

    try {
        await updateMember(route.params.id, form)
        router.push('/members/' + route.params.id)
    } catch (error) {
        const detail = error.response?.data?.detail

        errorMessage.value = typeof detail === 'string'
            ? detail
            : '입력한 회원 정보를 확인하세요.'
    } finally {
        saving.value = false
    }
}

onMounted(loadMember)
</script>

<template>
    <section class="page-layout" aria-labelledby="member-edit-title">
        <h1 id="member-edit-title" class="page-title">회원 수정</h1>

        <AppNotice v-if="loading" message="회원 정보를 불러오는 중입니다." />

        <div v-else-if="notFound" class="surface-panel">
            <AppNotice message="현재 조직에서 회원 정보를 조회할 수 없습니다." severity="warning" />
            <div class="action-row">
                <Button type="button" label="회원 목록" severity="secondary" @click="router.push('/members')" />
                <Button type="button" label="조직 목록" @click="router.push('/spaces')" />
            </div>
        </div>

        <MemberForm v-else-if="member" :member="member" :fields="workspace.fields"
            :saving="saving" submit-text="수정" @submit="saveMember"
            @cancel="router.push('/members/' + route.params.id)" />

        <AppNotice :message="errorMessage" severity="error" />
    </section>
</template>
