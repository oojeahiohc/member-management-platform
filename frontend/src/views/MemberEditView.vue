<script setup>
import { useRoute, useRouter } from 'vue-router'
import Button from 'primevue/button'
import MemberForm from '../components/MemberForm.vue'
import AppNotice from '../components/AppNotice.vue'
import { updateMember } from '../api/memberApi'
import { useMemberDetail } from '../composables/useMemberDetail'
import { useMemberSave } from '../composables/useMemberSave'
import { useWorkspace } from '../stores/workspace'

// 1. Router 및 상태
const route = useRoute()
const router = useRouter()
const workspace = useWorkspace()

// 2. 기존 회원 정보 조회
const { member, loading, notFound, errorMessage: loadError } = useMemberDetail(route.params.id)

// 3. 회원 수정
const { saving, errorMessage: saveError, conflict, saveMember } = useMemberSave(
    form => updateMember(route.params.id, { ...form, version: member.value.version }),
    '/members/' + route.params.id
)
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

        <AppNotice :message="loadError || saveError" severity="error" id="member-edit-error" />

        <!-- 충돌 시 작성 중인 값을 유지하고 사용자가 선택한 경우에만 다시 조회 -->
        <div v-if="conflict" class="surface-panel">
            <p id="reload-warning" class="form-note">최신 정보를 불러오면 현재 입력한 내용이 사라집니다. 필요한 내용을 먼저 복사해 주세요.</p>
            <div class="action-row">
                <Button type="button" label="최신 정보 불러오기"
                    aria-describedby="member-edit-error reload-warning" @click="router.go(0)" />
            </div>
        </div>
    </section>
</template>
