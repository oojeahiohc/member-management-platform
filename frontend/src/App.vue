<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'

import { useAuthStore } from './stores/authStore'
import { useWorkspace } from './stores/workspace'
import { logout as requestLogout } from './api/authApi'

// 1. Store 및 화면 상태
const auth = useAuthStore()
const workspace = useWorkspace()
const route = useRoute()

const loggingOut = ref(false)
const errorMessage = ref('')

// 2. 조직 선택 완료 여부
const ready = computed(() => {
  return (
    auth.isAuthenticated &&
    route.meta.requiresOrganization &&
    workspace.profile !== null
  )
})

// 3. 로그아웃 처리
async function logout() {
  if (loggingOut.value) return

  loggingOut.value = true
  errorMessage.value = ''

  try {
    // Server에서 JWT 폐기 및 Cookie 제거
    await requestLogout()

    // Client의 인증 및 조직 상태 제거
    auth.clearUser()
    workspace.clear()

    // Page를 다시 불러와 모든 Store의 상태 초기화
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
      <!-- 현재 Page를 다시 불러와 회원 Store 초기화 -->
      <a href="/spaces">내 조직</a>
      <template v-if="ready">
        <p>
          {{ workspace.profile.organization }}
          (ID: {{ workspace.profile.org_id }})
          · {{ auth.username }}
          · {{ workspace.profile.role }}
        </p>

        <RouterLink v-if="workspace.owner" to="/fields">
          항목 설정
        </RouterLink>

        <RouterLink to="/members">
          회원 목록
        </RouterLink>

        <RouterLink v-if="workspace.owner" to="/members/new">
          회원 등록
        </RouterLink>

        <RouterLink v-if="workspace.owner" to="/staff">
          조직 관리
        </RouterLink>
      </template>
      <button type="button" :disabled="loggingOut" @click="logout">
        로그아웃
      </button>
    </nav>
    <p v-if="errorMessage" role="alert">
      {{ errorMessage }}
    </p>
  </header>
  <main>
    <RouterView :key="route.fullPath" />
  </main>
</template>