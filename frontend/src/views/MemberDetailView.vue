<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'

import BasePanel from '../components/BasePanel.vue'
import { getMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Route 및 Workspace Store
const route = useRoute()
const workspace = useWorkspace()

const member = ref(null)
const loading = ref(false)
const errorMessage = ref('')
const notFound = ref(false)

// 2. 회원 상세 조회
async function loadMember() {
    loading.value = true
    member.value = null
    errorMessage.value = ''
    notFound.value = false

    try {
        const response = await getMember(route.params.id)

        member.value = response.data
    } catch (error) {
        console.error(error)

        // 현재 조직에서 조회할 수 없는 회원
        if (error.response?.status === 404) {
            notFound.value = true
        } else {
            errorMessage.value = '회원 정보를 불러오지 못했습니다.'
        }
    } finally {
        loading.value = false
    }
}

// 3. Component Mount 시 회원 상세 조회
onMounted(loadMember)
</script>


<template>
    <BasePanel aria-labelledby="member-detail-title">

        <template #header>
            <h2 id="member-detail-title">회원 상세</h2>
        </template>

        <!-- 4. 조회 상태 및 오류 표시 -->
        <p v-if="loading">
            회원 정보를 불러오는 중입니다.
        </p>

        <template v-else-if="notFound">

            <p role="alert">회원을 찾을 수 없습니다.</p>

            <p>
                현재 선택한 조직에서 회원 정보를 조회할 수 없습니다.
            </p>

        </template>

        <p v-else-if="errorMessage" role="alert">
            {{ errorMessage }}
        </p>

        <!-- 5. 회원 상세 정보 -->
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
            <dt>회원 상태</dt>
            <dd>{{ member.active ? '활성' : '비활성' }}</dd>
            <!-- 6. 모든 사용자 정의 항목 표시 -->
            <template v-for="field in workspace.fields" :key="field.id">
                <dt>{{ field.label }}</dt>
                <dd>{{ member.extra?.[field.id] ?? '-' }}</dd>
            </template>
        </dl>

        <!-- 7. 수정 및 목록 이동 -->
        <template #footer>
            <RouterLink v-if="member && workspace.owner" :to="'/members/' + member.member_id + '/edit'">
                수정
            </RouterLink>
            <RouterLink to="/members">
                회원 목록으로 이동
            </RouterLink>
            <!-- 404 발생 시 조직 목록 이동 제공 -->
            <a v-if="notFound" href="/spaces">
                조직 목록으로 이동
            </a>
        </template>
    </BasePanel>
</template>