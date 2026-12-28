<script setup>
import { onMounted, ref } from 'vue'
import Button from 'primevue/button'
import AppNotice from '../components/AppNotice.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import http from '../api/http'
import { useAuthStore } from '../stores/authStore'
import { useWorkspace } from '../stores/workspace'

// 1. 화면 상태
const auth = useAuthStore()
const workspace = useWorkspace()

const staff = ref([])
const username = ref('')
const name = ref(workspace.profile?.organization ?? '')

const message = ref('')
const severity = ref('info')
const busy = ref(false)
const loaded = ref(false)

const confirmTarget = ref(null)
const confirmMessage = ref('')

function showMessage(text, type) {
    message.value = text
    severity.value = type
}

function errorText(error, fallback) {
    const detail = error.response?.data?.detail
    return typeof detail === 'string' ? detail : fallback
}

// 2. 구성원 목록 조회 및 변경 요청
async function run(task, successMessage = '') {
    if (busy.value) return

    busy.value = true
    message.value = ''
    confirmMessage.value = ''

    let changed = false

    try {
        if (task) {
            await task()
            changed = true
            confirmTarget.value = null
        }

        staff.value = (await http.get('/staff')).data
        loaded.value = true

        if (successMessage) {
            showMessage(successMessage, 'success')
        }
    } catch (error) {
        if (changed) {
            showMessage('요청은 완료되었지만 목록을 갱신하지 못했습니다. 화면을 새로 고침하세요.', 'warning')
        } else {
            const text = errorText(error, '입력값과 권한을 확인하세요.')

            if (confirmTarget.value) {
                confirmMessage.value = text
            } else {
                showMessage(text, 'error')
            }
        }
    } finally {
        busy.value = false
    }
}

// 3. 조회 전용 구성원 초대
function invite() {
    if (!username.value.trim()) {
        showMessage('직원 아이디를 입력하세요.', 'warning')
        return
    }

    run(async () => {
        await http.post('/staff', null, {
            params: {
                username: username.value.trim()
            }
        })

        username.value = ''
    }, '초대를 보냈습니다.')
}

// 4. 초대 취소 및 권한 회수 확인
function selectStaff(user) {
    if (busy.value) return

    const action = user.accepted ? '권한 회수' : '초대 취소'

    confirmMessage.value = ''

    confirmTarget.value = {
        kind: 'staff',
        id: user.id,
        title: action,
        message: user.username + ' 계정의 ' + action + '을 진행하시겠습니까?',
        confirmText: action
    }
}

// 5. 조직 보관 확인
function selectArchive() {
    if (busy.value) return

    confirmMessage.value = ''

    confirmTarget.value = {
        kind: 'archive',
        title: '조직 보관',
        message: '조직을 보관하면 모든 구성원의 접근이 중지됩니다. 계속하시겠습니까?',
        confirmText: '보관'
    }
}

// 6. 조직명 변경 및 조직 보관
async function update(archive) {
    if (busy.value) return

    if (!archive && !name.value.trim()) {
        showMessage('조직명을 입력하세요.', 'warning')
        return
    }

    busy.value = true
    message.value = ''
    confirmMessage.value = ''

    try {
        if (archive) {
            await http.delete('/space')
        } else {
            await http.put('/space', {
                name: name.value.trim()
            })
        }

        // 기존 조직 선택 상태 제거 후 내 조직 이동
        auth.clearOrganization()
        location.replace('/spaces')
    } catch (error) {
        const text = errorText(error, '조직명과 권한을 확인하세요.')

        if (archive) {
            confirmMessage.value = text
        } else {
            showMessage(text, 'error')
        }
    } finally {
        busy.value = false
    }
}

// 7. 확인한 작업만 실행
function confirmAction() {
    if (busy.value || !confirmTarget.value) return

    const target = confirmTarget.value

    if (target.kind === 'archive') {
        update(true)
    } else {
        run(
            () => http.delete('/staff/' + target.id),
            target.confirmText + '가 완료되었습니다.'
        )
    }
}

onMounted(() => run())
</script>

<template>
    <section class="page-layout" aria-labelledby="staff-title">
        <h1 id="staff-title" class="page-title">조직 관리</h1>

        <AppNotice :message="message" :severity="severity" />

        <!-- CSS: 구성원 초대 Panel -->
        <section class="surface-panel">
            <h2 class="panel-heading">구성원 초대</h2>

            <form class="inline-form" @submit.prevent="invite">
                <div class="form-field">
                    <label class="form-field__label" for="staff-username">직원 아이디</label>
                    <input id="staff-username" class="native-control" v-model.trim="username"
                        placeholder="직원 아이디 입력" maxlength="40" :disabled="busy" required>
                </div>

                <Button type="submit" label="초대" :disabled="busy" />
            </form>
        </section>

        <!-- CSS: 구성원 및 초대 목록 -->
        <section class="surface-panel">
            <h2 class="panel-heading">구성원 및 초대 목록</h2>

            <AppNotice v-if="busy && !loaded" message="구성원 목록을 불러오는 중입니다." />
            <AppNotice v-else-if="loaded && !staff.length" message="등록된 구성원이 없습니다." />

            <div v-else class="settings-list">
                <article v-for="user in staff" :key="user.id" class="settings-item">
                    <div class="settings-item__body">
                        <strong>{{ user.username }}</strong>
                        <div>
                            <span class="status-tag" :class="{ 'status-tag--pending': !user.accepted }">
                                {{ user.accepted ? '조회 전용' : '수락 대기' }}
                            </span>
                        </div>
                    </div>

                    <Button type="button" severity="secondary"
                        :label="user.accepted ? '권한 회수' : '초대 취소'"
                        :disabled="busy" @click="selectStaff(user)" />
                </article>
            </div>
        </section>

        <!-- CSS: 조직 설정 Panel -->
        <section class="surface-panel">
            <h2 class="panel-heading">조직 설정</h2>

            <form class="inline-form" @submit.prevent="update(false)">
                <div class="form-field">
                    <label class="form-field__label" for="organization-name">조직명</label>
                    <input id="organization-name" class="native-control" v-model.trim="name"
                        maxlength="80" :disabled="busy" required>
                </div>

                <Button type="submit" label="이름 변경" :disabled="busy" />
            </form>

            <div class="action-row">
                <Button type="button" label="조직 보관" severity="danger"
                    :disabled="busy" @click="selectArchive" />
            </div>
        </section>
    </section>

    <!-- 공통 확인 Dialog -->
    <ConfirmDialog v-if="confirmTarget"
        :title="confirmTarget.title" :message="confirmTarget.message"
        :confirm-text="confirmTarget.confirmText" :busy="busy"
        :error-message="confirmMessage"
        @cancel="confirmTarget = null" @confirm="confirmAction" />
</template>
