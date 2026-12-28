<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

// PrimeVue Component
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Message from 'primevue/message'

import { login, signup } from '../api/authApi'
import { useAuthStore } from '../stores/authStore'

// 1. 인증 Store 및 화면 상태
const auth = useAuthStore()
const route = useRoute()

const username = ref('')
const password = ref('')
const signupMode = ref(false)
const busy = ref(false)
const signupComplete = ref(false)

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
    signupComplete.value = false

    const body = {
        username: username.value.trim().toLowerCase(),
        password: password.value
    }

    try {
        // 회원가입
        if (signupMode.value) {
            await signup(body)

            signupMode.value = false
            signupComplete.value = true
            message.value = '가입 완료. 로그인해 주세요.'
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
watch(signupMode, signup => {
    document.title = (signup ? '회원가입' : '로그인') + ' | Memberly'
})

function toggleMode() {
    signupMode.value = !signupMode.value
    password.value = ''
    message.value = ''
    signupComplete.value = false
}
</script>

<template>
    <!-- CSS: 로그인 페이지 전체 Layout -->
    <div class="login-page">
        <!-- CSS: 로그인 영역의 너비 및 배치 -->
        <section class="login-card" aria-labelledby="login-brand">
            <!-- CSS: 브랜드 글꼴, 크기 및 문자별 색상 -->
            <h1 id="login-brand" class="login-brand"
                :aria-label="signupMode ? 'Memberly 회원가입' : 'Memberly 로그인'">
                <span class="login-brand__initial">M</span>ember<span class="login-brand__suffix">ly</span>
            </h1>

            <!-- CSS: Form Layout 및 내부 간격 -->
            <form class="login-form" @submit.prevent="submit">
                <!-- CSS: 입력 항목 사이의 간격 -->
                <div class="login-fields">
                    <template v-if="signupMode">
                        <!-- CSS: 회원가입 제목 및 안내 문구 -->
                        <h2 class="login-signup-heading">회원가입</h2>
                        <p class="login-signup-note">
                            <span id="username-help">아이디는 영문 소문자로 시작하며 영문 소문자, 숫자, 밑줄로 3~40자를 입력하세요.</span>
                            <br>
                            <span id="password-help">비밀번호는 15~128자를 입력하세요.</span>
                        </p>
                    </template>

                    <!-- CSS: Label과 Input 사이의 간격 -->
                    <div class="form-field">
                        <!-- CSS: Label 글꼴 및 색상 -->
                        <label class="form-field__label" for="username">아이디</label>
                        <!-- PrimeVue Style: fluid로 부모 영역의 전체 너비 사용 -->
                        <InputText id="username" v-model.trim="username" fluid
                            :aria-describedby="signupMode ? 'username-help' : undefined"
                            autocomplete="username" placeholder="아이디를 입력해 주세요."
                            :pattern="signupMode ? '[a-z][a-z0-9_]{2,39}' : undefined" :disabled="busy" required />
                    </div>

                    <!-- CSS: Label과 Input 사이의 간격 -->
                    <div class="form-field">
                        <label class="form-field__label" for="password">비밀번호</label>
                        <!-- PrimeVue Style: fluid로 부모 영역의 전체 너비 사용 -->
                        <InputText id="password" v-model="password" type="password" fluid
                            :aria-describedby="signupMode ? 'password-help' : undefined"
                            placeholder="비밀번호를 입력해 주세요." :minlength="signupMode ? 15 : undefined"
                            :maxlength="signupMode ? 128 : undefined"
                            :autocomplete="signupMode ? 'new-password' : 'current-password'" :disabled="busy" required />
                    </div>
                </div>

                <!-- CSS: Button 및 안내 메시지 사이의 간격 -->
                <div class="login-actions">
                    <!-- CSS: Submit Button 디자인 -->
                    <Button class="login-submit" type="submit" :loading="busy" :aria-busy="busy"
                        :label="busy ? '처리 중' : signupMode ? '가입하기' : '로그인'" />

                    <!-- CSS: 화면 전환 안내 문구의 배치 및 디자인 -->
                    <p class="login-switch">
                        {{ signupMode ? '이미 회원이신가요?' : '회원이 아니신가요?' }}
                        <!-- CSS: 화면 전환 Button 디자인 -->
                        <!-- PrimeVue Style: variant="link"로 링크 형태의 Button 적용 -->
                        <Button class="login-switch__button" type="button" variant="link"
                            :label="signupMode ? '로그인으로 돌아가기' : '회원가입'"
                            :disabled="busy" @click="toggleMode" />
                    </p>

                    <!-- PrimeVue Style: severity로 성공 및 오류 스타일 구분 -->
                    <!-- PrimeVue Style: variant="simple"로 배경과 테두리 없는 스타일 적용 -->
                    <!-- PrimeVue Style: size="small"로 작은 크기 적용 -->
                    <Message v-if="message" :severity="signupComplete ? 'success' : 'error'" variant="simple" size="small"
                        :pt="{ root: { role: 'status', 'aria-live': 'polite' } }">{{ message }}</Message>
                </div>
            </form>
        </section>
    </div>
</template>

<!-- CSS: 로그인 화면 전용 외부 CSS 파일 적용 -->
<style scoped src="../styles/login.css"></style>
