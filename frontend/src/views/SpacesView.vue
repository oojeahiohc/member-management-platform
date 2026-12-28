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
import { errorText } from '../utils/apiError'

// 1. 화면 상태
const auth = useAuthStore()
const route = useRoute()

const spaces = ref([])
const name = ref('')
const current = ref('')
const next = ref('')

const message = ref('')
const severity = ref('error')
const dialogMessage = ref('')
const busy = ref(false)
const loaded = ref(false)
const dialogOpen = ref(false)
const dialogMode = ref('create')

// 2. 조직 목록 조회 및 변경 요청
async function refresh(warning = '') {
    if (busy.value) return

    busy.value = true
    message.value = ''

    try {
        spaces.value = (await http.get('/spaces')).data
        loaded.value = true
    } catch (error) {
        severity.value = warning ? 'warning' : 'error'
        message.value = warning || errorText(error, '요청을 처리하지 못했습니다.')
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
    if (busy.value) return
    if (!name.value.trim()) {
        dialogMessage.value = '조직명을 입력하세요.'
        return
    }

    busy.value = true
    dialogMessage.value = ''

    try {
        const { data } = await http.post('/spaces', {
            name: name.value.trim()
        })

        // 목록 갱신이 실패해도 생성이 완료된 조직은 화면에 유지
        spaces.value.push({ ...data, role: 'owner', accepted: true })
        dialogOpen.value = false
    } catch (error) {
        dialogMessage.value = errorText(error, '조직을 생성하지 못했습니다.')
        return
    } finally {
        busy.value = false
    }

    // 생성 성공과 목록 조회 실패를 구분
    await refresh('조직을 생성했지만 조직 목록을 갱신하지 못했습니다. 새로 고침을 눌러 주세요.')
}

// 5. 조직 입장 및 초대 수락
function enter(space) {
    if (busy.value || !space.accepted) return

    auth.selectOrganization(space.id)
    location.replace('/members')
}

async function accept(space) {
    if (busy.value || space.accepted) return

    busy.value = true
    message.value = ''

    try {
        await http.post('/spaces/' + space.id + '/accept')
        // 목록 갱신이 실패해도 수락이 완료된 초대는 다시 표시하지 않음
        space.accepted = true
    } catch (error) {
        severity.value = 'error'
        message.value = errorText(error, '초대를 수락하지 못했습니다.')
        return
    } finally {
        busy.value = false
    }

    await refresh('초대를 수락했지만 조직 목록을 갱신하지 못했습니다. 새로 고침을 눌러 주세요.')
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

        <AppNotice :message="message" :severity="severity" />
        <p v-if="busy && !loaded" role="status">조직 목록을 불러오는 중입니다.</p>
        <p v-else-if="loaded && !spaces.length">조직을 만들거나 관리자에게 초대를 요청하세요.</p>

        <!-- CSS: 화면 너비에 따라 Card 열 개수 변경 -->
        <div v-else class="space-list">
            <article v-for="space in spaces" :key="space.id" class="surface-panel space-card">
                <div class="space-card__title">
                    <h2>{{ space.name }}</h2>
                    <Button v-if="space.accepted" type="button" label="입장" :aria-label="space.name + ' ' + space.id + '번 입장'"
                        :disabled="busy" @click="enter(space)" />
                    <Button v-else type="button" label="초대 수락" :aria-label="space.name + ' ' + space.id + '번 초대 수락'"
                        :disabled="busy" @click="accept(space)" />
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
                    autofocus @input="dialogMessage = ''" :aria-invalid="dialogMessage && !name.trim() ? true : undefined"
                    :aria-describedby="dialogMessage ? 'space-error' : undefined"
                    :disabled="busy" required />
            </div>

            <template v-else>
                <div class="form-field">
                    <label class="form-field__label" for="current-password">현재 비밀번호</label>
                    <InputText id="current-password" v-model="current" type="password" fluid
                        autocomplete="current-password" autofocus :disabled="busy" required />
                </div>
                <div class="form-field">
                    <label class="form-field__label" for="new-password">새 비밀번호</label>
                    <InputText id="new-password" v-model="next" type="password" fluid minlength="15" maxlength="128"
                        autocomplete="new-password" aria-describedby="new-password-help" :disabled="busy" required />
                    <p id="new-password-help" class="form-note">15~128자를 입력하세요.</p>
                </div>
                <p class="dialog-copy">비밀번호 변경 후 다시 로그인해야 합니다.</p>
            </template>

            <AppNotice id="space-error" :message="dialogMessage" severity="error" />

            <div class="dialog-actions">
                <Button type="button" label="취소" severity="secondary" :disabled="busy" @click="dialogOpen = false" />
                <Button type="submit" :label="dialogMode === 'create' ? '생성' : '변경'"
                    :loading="busy" :aria-busy="busy" :disabled="busy" />
            </div>
        </form>
    </Dialog>
</template>
