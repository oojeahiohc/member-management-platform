<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import BasePanel from '../components/BasePanel.vue'
import { getMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Route 및 반응형 상태 선언
const route = useRoute()
const member = ref(null)
const loading = ref(false)
const errorMessage = ref('')
const workspace = useWorkspace()

// 2. 회원 상세 조회
async function loadMember() {
    loading.value = true
    errorMessage.value = ''

    try {
        // URL의 회원 번호를 이용하여 회원 정보 조회
        const response = await getMember(route.params.id)
        member.value = response.data
    } catch (error) {
        console.error(error)
        errorMessage.value = '회원 정보를 불러오지 못했습니다.'
    } finally {
        loading.value = false
    }
}

onMounted(loadMember)
</script>
<!-- 3. BasePanel 및 Slot 적용 -->
<template>
    <BasePanel aria-labelledby="member-detail-title">
        <!-- header Slot: 회원 상세 제목 -->
        <template #header>
            <h2 id="member-detail-title">회원 상세</h2>
        </template>
        <!-- 기본 Slot: 로딩, 오류 및 회원 정보 -->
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
        <!-- footer Slot: 수정 및 목록 이동 링크 -->
        <template #footer>
            <RouterLink v-if="member && workspace.owner" :to="'/members/' + member.member_id + '/edit'">
                수정
            </RouterLink>
            <RouterLink to="/members">목록</RouterLink>
        </template>
    </BasePanel>
</template>