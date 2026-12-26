<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'

import { login, signup } from '../api/authApi'
import { useAuthStore } from '../stores/authStore'

// 1. 인증 Store 및 화면 상태
const auth = useAuthStore()
const route = useRoute()

const username = ref('')
const password = ref('')
const signupMode = ref(false)
const busy = ref(false)

const message = ref(
    route.query.unavailable === '1'
        ? '인증 상태를 확인하지 못했습니다.'
        : ''
)

// 2. 회원가입 및 로그인 처리
async function submit() {
    if (busy.value) return

    busy.value = true
    message.value = ''

    const body = {
        username: username.value.trim().toLowerCase(),
        password: password.value
    }

    try {
        // 회원가입
        if (signupMode.value) {
            await signup(body)

            signupMode.value = false
            message.value = '가입했습니다. 로그인하세요.'
        }

        // 로그인
        else {
            const { data } = await login(body)

            auth.startSession(data)

            location.replace('/spaces')
        }
    } catch (error) {
        const status = error.response?.status

        if (status === 409) {
            message.value = '다른 아이디를 사용하세요.'
        } else if (status === 422) {
            message.value = '아이디와 비밀번호 입력 조건을 확인하세요.'
        } else if (status === 401) {
            message.value = '아이디와 비밀번호를 확인하세요.'
        } else {
            message.value = '요청을 처리하지 못했습니다.'
        }
    } finally {
        password.value = ''
        busy.value = false
    }
}

// 3. 로그인 및 회원가입 화면 전환
function toggleMode() {
    signupMode.value = !signupMode.value
    password.value = ''
    message.value = ''
}
</script>
<template>
    <h2>{{ signupMode ? '회원가입' : '로그인' }}</h2>
    <form @submit.prevent="submit">
        <p v-if="signupMode">
            아이디: 영문 소문자로 시작하는 영문 소문자, 숫자, 밑줄 3~40자
            <br>
            비밀번호: 15~128자
        </p>
        <p>
            <label for="username">아이디</label>
            <input id="username" v-model.trim="username" autocomplete="username"
                :pattern="signupMode ? '[a-z][a-z0-9_]{2,39}' : undefined" required>
        </p>
        <p>
            <label for="password">비밀번호</label>
            <input id="password" v-model="password" type="password" :minlength="signupMode ? 15 : undefined"
                :maxlength="signupMode ? 128 : undefined"
                :autocomplete="signupMode ? 'new-password' : 'current-password'" required>
        </p>
        <button type="submit" :disabled="busy">
            {{ signupMode ? '가입하기' : '로그인' }}
        </button>

        <button type="button" :disabled="busy" @click="toggleMode">
            {{ signupMode ? '로그인으로 돌아가기' : '회원가입' }}
        </button>
    </form>
    <p v-if="message" role="status">{{ message }}</p>
</template>