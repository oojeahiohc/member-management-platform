<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { login } from '../api/authApi'
import { useAuthStore } from '../stores/authStore'

// 1. Route, Router 및 Store
const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

// 2. 반응형 상태
const form = reactive({
    username: '',
    password: ''
})

const submitting = ref(false)

const errorMessage = ref(
    route.query.unavailable === '1'
        ? '인증 상태를 확인하지 못했습니다.'
        : ''
)

// 3. 로그인 처리
async function submitLogin() {
    if (submitting.value) {
        return
    }

    submitting.value = true
    errorMessage.value = ''

    try {
        const response = await login({
            username: form.username,
            password: form.password
        })

        // 사용자 아이디 및 CSRF Token 저장
        auth.setUser(response.data)

        // 외부 URL 등 임의 경로로 이동하지 않도록 허용된 회원 화면만 이동
        const path = route.query.redirect
        const valid =
            typeof path === 'string' &&
            /^\/members(?:\/new|\/\d+(?:\/edit)?)?$/.test(path)

        await router.replace(valid ? path : '/members')
    } catch {
        errorMessage.value = '로그인하지 못했습니다.'
    } finally {
        form.password = ''
        submitting.value = false
    }
}
</script>

<template>
    <form @submit.prevent="submitLogin">
        <p>
            <label for="username">아이디</label>
            <input
                id="username"
                v-model="form.username"
                autocomplete="username"
                required
            >
        </p>

        <p>
            <label for="password">비밀번호</label>
            <input
                id="password"
                v-model="form.password"
                type="password"
                autocomplete="current-password"
                required
            >
        </p>

        <button type="submit" :disabled="submitting">
            {{ submitting ? '로그인 중...' : '로그인' }}
        </button>

        <p v-if="errorMessage" role="alert">
            {{ errorMessage }}
        </p>
    </form>
</template>