<script setup>
import { onMounted, ref } from 'vue'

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
const busy = ref(false)

// 2. 직원 목록 조회 및 변경 요청 처리
async function run(task) {
    if (busy.value) return

    busy.value = true
    message.value = ''

    try {
        if (task) await task()

        staff.value = (await http.get('/staff')).data
    } catch (error) {
        const detail = error.response?.data?.detail

        message.value = typeof detail === 'string'
            ? detail
            : '입력값과 권한을 확인하세요.'
    } finally {
        busy.value = false
    }
}

// 3. 직원 초대
function invite() {
    run(async () => {

        await http.post('/staff', null, {
            params: {
                username: username.value
            }
        })

        username.value = ''
    })
}

// 4. 초대 취소 및 직원 권한 회수
function revoke(user) {
    const action = user.accepted ? '권한을 회수' : '초대를 취소'

    if (!confirm(`${user.username} 계정의 ${action}하시겠습니까?`)) {
        return
    }

    run(() => http.delete('/staff/' + user.id))
}

// 5. 조직명 변경 및 조직 보관
async function update(archive) {
    if (busy.value) return

    if (
        archive &&
        !confirm('조직을 보관하면 모든 구성원의 접근이 중지됩니다. 계속하시겠습니까?')
    ) {
        return
    }

    busy.value = true
    message.value = ''

    try {
        if (archive) {
            await http.delete('/space')
        } else {
            await http.put('/space', {
                name: name.value
            })
        }

        auth.clearOrganization()

        location.replace('/spaces')
    } catch (error) {
        const detail = error.response?.data?.detail

        message.value = typeof detail === 'string'
            ? detail
            : '조직명과 권한을 확인하세요.'
    } finally {
        busy.value = false
    }
}

onMounted(() => run())
</script>
<template>
    <h2>조직 관리</h2>
    <p v-if="message" role="alert">{{ message }}</p>
    <!-- 직원 초대 -->
    <form @submit.prevent="invite">
        <label for="staff-username">직원 아이디</label>
        <input id="staff-username" v-model.trim="username" required>
        <button type="submit" :disabled="busy">
            조회 직원 초대
        </button>
    </form>
    <!-- 직원 및 초대 목록 -->
    <ul>
        <li v-for="user in staff" :key="user.id">
            {{ user.username }} · {{ user.accepted ? '수락 완료' : '수락 대기' }}
            <button type="button" :disabled="busy" @click="revoke(user)">
                {{ user.accepted ? '권한 회수' : '초대 취소' }}
            </button>
        </li>
    </ul>
    <!-- 조직명 변경 -->
    <form @submit.prevent="update(false)">
        <label for="organization-name">조직명</label>
        <input id="organization-name" v-model.trim="name" required maxlength="80">
        <button type="submit" :disabled="busy">
            이름 변경
        </button>
    </form>
    <!-- 조직 보관 -->
    <button type="button" :disabled="busy" @click="update(true)">
        조직 보관
    </button>
</template>