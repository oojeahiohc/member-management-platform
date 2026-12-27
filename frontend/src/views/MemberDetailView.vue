<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import Button from 'primevue/button'
import AppNotice from '../components/AppNotice.vue'
import { getMember } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Router 및 상태
const route = useRoute()
const router = useRouter()
const workspace = useWorkspace()

const member = ref(null)
const loading = ref(true)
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
        if (error.response?.status === 404) {
            notFound.value = true
        } else {
            errorMessage.value = '회원 정보를 불러오지 못했습니다.'
        }
    } finally {
        loading.value = false
    }
}

onMounted(loadMember)
</script>

<template>
    <section class="page-layout" aria-labelledby="member-detail-title">
        <h1 id="member-detail-title" class="page-title">회원 상세</h1>

        <AppNotice v-if="loading" message="회원 정보를 불러오는 중입니다." />

        <AppNotice v-else-if="notFound" message="현재 선택한 조직에서 회원 정보를 조회할 수 없습니다." severity="warning" />

        <AppNotice v-else-if="errorMessage" :message="errorMessage" severity="error" />

        <template v-else-if="member">
            <!-- CSS: 기본 정보 Panel -->
            <section class="surface-panel">
                <div class="page-heading">
                    <h2 class="panel-heading">{{ member.name }}</h2>
                    <span class="status-tag" :class="{ 'status-tag--owner': member.active }">
                        {{ member.active ? '활성' : '비활성' }}
                    </span>
                </div>

                <dl class="detail-grid">
                    <div>
                        <dt>회원 번호</dt>
                        <dd>{{ member.member_id }}</dd>
                    </div>
                    <div>
                        <dt>나이</dt>
                        <dd>{{ member.age }}세</dd>
                    </div>
                    <div>
                        <dt>성별</dt>
                        <dd>{{ member.gender }}</dd>
                    </div>
                    <div>
                        <dt>지역</dt>
                        <dd>{{ member.region }}</dd>
                    </div>
                </dl>
            </section>

            <!-- CSS: 사용자 정의 항목 Panel -->
            <section v-if="workspace.fields.length" class="surface-panel">
                <h2 class="panel-heading">사용자 정의 항목</h2>

                <dl class="detail-grid">
                    <div v-for="field in workspace.fields" :key="field.id">
                        <dt>{{ field.label }}</dt>
                        <dd>{{ member.extra?.[field.id] ?? '-' }}</dd>
                    </div>
                </dl>
            </section>
        </template>

        <!-- 기존 조직 접근 오류 대응 및 이동 기능 유지 -->
        <div v-if="!loading" class="action-row">
            <Button type="button" label="목록" severity="secondary" @click="router.push('/members')" />
            <Button v-if="notFound" type="button" label="조직 목록" @click="router.push('/spaces')" />
            <Button v-if="member && workspace.owner" type="button" label="수정"
                @click="router.push('/members/' + member.member_id + '/edit')" />
        </div>
    </section>
</template>
