<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import MemberForm from '../components/MemberForm.vue'
import { getMember, updateMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Route, Router 및 Workspace Store
const route = useRoute()
const router = useRouter()
const workspace = useWorkspace()

const member = ref(null)
const loading = ref(false)
const saving = ref(false)
const errorMessage = ref('')

// 2. 기존 회원 정보 조회
async function loadMember() {
    loading.value = true
    errorMessage.value = ''

    try {
        const response = await getMember(route.params.id)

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
    if (saving.value) return

    saving.value = true
    errorMessage.value = ''

    try {
        // MemberForm에서 수정한 기본 입력값과 extra 전달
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

// 4. Component Mount 시 회원 정보 조회
onMounted(loadMember)
</script>

<template>
    <section aria-labelledby="member-edit-title">
        <h2 id="member-edit-title">회원 수정</h2>
        <p v-if="loading">
            회원 정보를 불러오는 중입니다.
        </p>
        <!-- 기존 회원 정보 및 조직별 사용자 정의 항목 전달 -->
        <MemberForm v-else-if="member" :member="member" :fields="workspace.fields" :saving="saving" submit-text="수정"
            @submit="saveMember" />
        <p v-if="errorMessage" role="alert">
            {{ errorMessage }}
        </p>
    </section>
</template>