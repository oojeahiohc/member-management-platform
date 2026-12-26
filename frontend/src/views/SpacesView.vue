<script setup>
import { onMounted, ref } from 'vue'

import http from '../api/http'
import { changePassword } from '../api/authApi'
import { useAuthStore } from '../stores/authStore'

// 1. 화면 상태
const auth = useAuthStore()

const spaces = ref([])
const name = ref('')

const current = ref('')
const next = ref('')

const message = ref('')
const busy = ref(false)
const loaded = ref(false)

// 2. 조직 목록 조회 및 변경 요청 처리
async function refresh(task) {
    if (busy.value) return

    busy.value = true
    message.value = ''

    try {
        if (task) await task()

        spaces.value = (await http.get('/spaces')).data

        loaded.value = true
    } catch (error) {
        const detail = error.response?.data?.detail

        message.value = typeof detail === 'string'
            ? detail
            : '요청을 처리하지 못했습니다.'
    } finally {
        busy.value = false
    }
}

// 3. 조직 생성
function create() {
    refresh(async () => {
        await http.post('/spaces', {
            name: name.value
        })

        name.value = ''
    })
}

// 4. 조직 입장
function enter(space) {
    if (busy.value || !space.accepted) return

    auth.selectOrganization(space.id)

    // Page를 다시 불러와 기존 Pinia 상태 초기화
    location.replace('/members')
}

// 5. 초대 수락
function accept(id) {
    refresh(() => {
        return http.post('/spaces/' + id + '/accept')
    })
}

// 6. 비밀번호 변경
async function change() {
    if (busy.value) return

    busy.value = true
    message.value = ''

    try {
        await changePassword({
            current: current.value,
            new: next.value
        })

        // Backend에서 기존 JWT 무효화 및 Cookie 제거 완료
        auth.clearUser()

        location.replace('/login')
    } catch (error) {
        const detail = error.response?.data?.detail

        message.value = typeof detail === 'string'
            ? detail
            : '현재 비밀번호와 새 비밀번호를 확인하세요.'
    } finally {
        current.value = ''
        next.value = ''
        busy.value = false
    }
}

onMounted(() => refresh())
</script>
<template>
    <h2>내 조직</h2>
    <p v-if="message" role="alert">{{ message }}</p>
    <!-- 조직 생성 -->
    <form @submit.prevent="create">
        <label for="space-name">조직 이름</label>
        <input id="space-name" v-model.trim="name" maxlength="80" required>
        <button type="submit" :disabled="busy">
            조직 만들기
        </button>
    </form>
    <!-- 조직 목록 -->
    <p v-if="loaded && !busy && !spaces.length">
        조직을 만들거나 관리자에게 초대를 요청하세요.
    </p>

    <ul>
        <li v-for="space in spaces" :key="space.id">
            {{ space.name }} (ID: {{ space.id }}) · {{ space.role }}
            <!-- 초대 수락 여부에 따라 Button 표시 -->
            <button v-if="space.accepted" type="button" :disabled="busy" @click="enter(space)">
                입장
            </button>
            <button v-else type="button" :disabled="busy" @click="accept(space.id)">
                초대 수락
            </button>
        </li>
    </ul>
    <button type="button" :disabled="busy" @click="refresh()">
        조직 목록 새로고침
    </button>
    <!-- 비밀번호 변경 -->
    <h3>비밀번호 변경</h3>
    <form @submit.prevent="change">
        <p>
            <label for="current-password">현재 비밀번호</label>
            <input id="current-password" v-model="current" type="password" autocomplete="current-password" required>
        </p>
        <p>
            <label for="new-password">새 비밀번호</label>
            <input id="new-password" v-model="next" type="password" autocomplete="new-password" minlength="15"
                maxlength="128" required>
        </p>
        <button type="submit" :disabled="busy">
            변경 후 다시 로그인
        </button>
    </form>
</template>