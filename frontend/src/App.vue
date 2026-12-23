<script setup>
import { ref } from 'vue'
import { useAuthStore } from './stores/authStore'
import { logout as requestLogout } from './api/authApi'

// 1. 인증 Store 및 상태
const auth = useAuthStore()

const loggingOut = ref(false)
const errorMessage = ref('')

// 2. 로그아웃 처리
async function logout() {
  if (loggingOut.value) {
    return
  }

  loggingOut.value = true
  errorMessage.value = ''

  try {
    // Server에서 JWT 폐기 및 Cookie 삭제
    await requestLogout()

    // Frontend 인증 상태 초기화
    auth.clearUser()

    // Page를 다시 불러와 로그인 화면 이동 및 Member Store 메모리 상태 초기화
    location.replace('/login')
  } catch {
    errorMessage.value = '로그아웃하지 못했습니다.'
  } finally {
    loggingOut.value = false
  }
}
</script>
<template>
  <header>
    <h1>회원 관리 프로그램</h1>
    <nav v-if="auth.isAuthenticated" aria-label="주요 메뉴">
      <ul>
        <li>
          <RouterLink to="/members">회원 목록</RouterLink>
        </li>
        <li>
          <RouterLink to="/members/new">회원 등록</RouterLink>
        </li>
        <li>
          <button type="button" :disabled="loggingOut" @click="logout">
            로그아웃
          </button>
        </li>
      </ul>
    </nav>
    <p v-if="errorMessage" role="alert">
      {{ errorMessage }}
    </p>
  </header>
  <main>
    <RouterView />
  </main>
</template>