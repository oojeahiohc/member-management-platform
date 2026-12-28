<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import AppNotice from '../components/AppNotice.vue'
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Dialog from 'primevue/dialog'
import http from '../api/http'
import { changePassword } from '../api/authApi'
import { useAuthStore } from '../stores/authStore'

// 1. 화면 상태
const auth = useAuthStore()
const route = useRoute()

const spaces = ref([])
const name = ref('')
const current = ref('')
const next = ref('')

const message = ref('')
const dialogMessage = ref('')
const busy = ref(false)
const loaded = ref(false)
const dialogOpen = ref(false)
const dialogMode = ref('create')

function errorText(error, fallback) {
    const detail = error.response?.data?.detail
    return typeof detail === 'string' ? detail : fallback
}

// 2. 조직 목록 조회 및 변경 요청
async function refresh(task) {
    if (busy.value) return

    busy.value = true
    message.value = ''

    try {
        if (task) await task()

        spaces.value = (await http.get('/spaces')).data
        loaded.value = true
    } catch (error) {
        message.value = errorText(error, '요청을 처리하지 못했습니다.')
    } finally {
        busy.value = false
    }
}

// 3. Dialog 입력 상태 관리
function resetDialog() {
    name.value = ''
    current.value = ''
    next.value = ''
    dialogMessage.value = ''
}

function openDialog(mode) {
    if (busy.value) return

    resetDialog()
    dialogMode.value = mode
    dialogOpen.value = true
}

// 4. 조직 생성
async function create() {
    if (busy.value || !name.value.trim()) return

    busy.value = true
    dialogMessage.value = ''

    try {
        await http.post('/spaces', {
            name: name.value.trim()
        })

        dialogOpen.value = false
    } catch (error) {
        dialogMessage.value = errorText(error, '조직을 생성하지 못했습니다.')
        return
    } finally {
        busy.value = false
    }

    // 생성 성공과 목록 조회 실패를 구분
    await refresh()
}

// 5. 조직 입장 및 초대 수락
function enter(space) {
    if (busy.value || !space.accepted) return

    auth.selectOrganization(space.id)
    location.replace('/members')
}

function accept(id) {
    refresh(() => http.post('/spaces/' + id + '/accept'))
}

// 6. 비밀번호 변경
async function change() {
    if (busy.value) return

    busy.value = true
    dialogMessage.value = ''

    try {
        await changePassword({
            current: current.value,
            new: next.value
        })

        auth.clearUser()
        location.replace('/login')
    } catch (error) {
        dialogMessage.value = errorText(error, '현재 비밀번호와 새 비밀번호를 확인하세요.')
    } finally {
        current.value = ''
        next.value = ''
        busy.value = false
    }
}

// 7. 조직별 상태 Label
function statusOf(space) {
    if (!space.accepted) {
        return { label: '수락 대기', style: 'status-tag--pending' }
    }

    if (space.role === 'owner') {
        return { label: '관리자', style: 'status-tag--owner' }
    }

    return { label: '조회 전용', style: '' }
}

onMounted(() => refresh())
</script>

<template>
    <section class="page-layout" aria-labelledby="spaces-title">
        <!-- CSS: 상단 보조 Button -->
        <div class="action-row">
            <button class="neutral-button" type="button" :disabled="busy" @click="refresh()">
                새로 고침
            </button>
            <Button type="button" severity="secondary" label="비밀번호 변경" :disabled="busy"
                @click="openDialog('password')" />
        </div>

        <div class="page-heading">
            <h1 id="spaces-title" class="page-title">내 조직</h1>
            <Button type="button" icon="pi pi-plus" label="조직 만들기" :disabled="busy" @click="openDialog('create')" />
        </div>

        <AppNotice v-if="route.query.organizationUnavailable === '1'"
            message="조직 접근 권한과 연결 상태를 확인하세요." severity="warning" />

        <AppNotice :message="message" severity="error" />
        <p v-if="busy && !loaded">조직 목록을 불러오는 중입니다.</p>
        <p v-else-if="loaded && !spaces.length">조직을 만들거나 관리자에게 초대를 요청하세요.</p>

        <!-- CSS: 화면 너비에 따라 Card 열 개수 변경 -->
        <div v-else class="space-list">
            <article v-for="space in spaces" :key="space.id" class="surface-panel space-card">
                <div class="space-card__title">
                    <h2>{{ space.name }}</h2>
                    <Button v-if="space.accepted" type="button" label="입장" :disabled="busy" @click="enter(space)" />
                    <Button v-else type="button" label="초대 수락" :disabled="busy" @click="accept(space.id)" />
                </div>

                <!-- CSS: 상태별 배경색 20% 및 Border -->
                <span class="status-tag" :class="statusOf(space).style">
                    {{ statusOf(space).label }}
                </span>
                <small>조직 ID: {{ space.id }}</small>
            </article>
        </div>
    </section>

    <!-- PrimeVue Dialog: 조직 생성 및 비밀번호 변경 -->
    <Dialog v-model:visible="dialogOpen" class="app-dialog" modal :draggable="false" :closable="!busy"
        :close-on-escape="!busy" :header="dialogMode === 'create' ? '조직 만들기' : '비밀번호 변경'" @hide="resetDialog">
        <form class="dialog-form" @submit.prevent="dialogMode === 'create' ? create() : change()">
            <div v-if="dialogMode === 'create'" class="form-field">
                <label class="form-field__label" for="space-name">조직명</label>
                <InputText id="space-name" v-model="name" fluid maxlength="80" placeholder="조직 이름을 입력해 주세요."
                    :disabled="busy" required />
            </div>

            <template v-else>
                <div class="form-field">
                    <label class="form-field__label" for="current-password">현재 비밀번호</label>
                    <InputText id="current-password" v-model="current" type="password" fluid
                        autocomplete="current-password" :disabled="busy" required />
                </div>
                <div class="form-field">
                    <label class="form-field__label" for="new-password">새 비밀번호</label>
                    <InputText id="new-password" v-model="next" type="password" fluid minlength="15" maxlength="128"
                        autocomplete="new-password" :disabled="busy" required />
                </div>
                <p class="dialog-copy">비밀번호 변경 후 다시 로그인해야 합니다.</p>
            </template>

            <AppNotice :message="dialogMessage" severity="error" />

            <div class="dialog-actions">
                <Button type="button" label="취소" severity="secondary" :disabled="busy" @click="dialogOpen = false" />
                <Button type="submit" :label="dialogMode === 'create' ? '생성' : '변경'" :loading="busy" :disabled="busy" />
            </div>
        </form>
    </Dialog>
</template>