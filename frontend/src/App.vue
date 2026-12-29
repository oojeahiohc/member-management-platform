<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import Button from 'primevue/button'
import Select from 'primevue/select'
import AppNotice from './components/AppNotice.vue'
import http from './api/http'
import { useAuthStore } from './stores/authStore'
import { useWorkspace } from './stores/workspace'
import { logout as requestLogout } from './api/authApi'

// 1. 인증 및 조직 상태
const auth = useAuthStore()
const workspace = useWorkspace()
const route = useRoute()

const loggingOut = ref(false)
const errorMessage = ref('')
const organizations = ref([])
const loadingOrganizations = ref(false)
const switching = ref(false)
const organizationError = ref('')

const ready = computed(() => {
  return (
    auth.isAuthenticated &&
    route.meta.requiresOrganization &&
    workspace.profile !== null
  )
})

// 2. 조직 선택 Dropdown
const currentOrgId = computed(() => {
  return workspace.profile ? String(workspace.profile.org_id) : ''
})

const organizationOptions = computed(() => {
  const list = organizations.value
  const current = workspace.profile

  // 목록 조회 전에도 현재 조직명 표시
  const options = list.map(space => ({
    id: String(space.id),
    name: String(space.id) === currentOrgId.value
      ? current?.organization ?? space.name
      : space.name
  }))

  if (current && !options.some(item => item.id === currentOrgId.value)) {
    options.unshift({
      id: currentOrgId.value,
      name: current.organization
    })
  }

  // 동일한 조직명은 ID로 구분
  return options.map(item => ({
    value: item.id,
    label: options.filter(option => option.name === item.name).length > 1
      ? item.name + ' (ID: ' + item.id + ')'
      : item.name
  }))
})

// 조직에 입장하면 선택 가능한 조직 조회
watch(ready, async (value, _, onCleanup) => {
  if (!value) {
    organizations.value = []
    organizationError.value = ''
    loadingOrganizations.value = false
    return
  }

  let cancelled = false
  onCleanup(() => { cancelled = true })

  loadingOrganizations.value = true
  organizationError.value = ''

  try {
    const { data } = await http.get('/spaces')

    if (!cancelled) {
      organizations.value = data.filter(space => space.accepted)
    }
  } catch {
    if (!cancelled) {
      organizationError.value = '조직 목록을 불러오지 못했습니다.'
    }
  } finally {
    if (!cancelled) loadingOrganizations.value = false
  }
}, { immediate: true })

// 3. 조직 전환
function switchOrganization(value) {
  if (switching.value || loggingOut.value) return

  if (value === currentOrgId.value) return

  const target = organizations.value.find(space => String(space.id) === value)

  if (!target) return

  switching.value = true

  // 조직 ID 저장 및 Store 초기화를 위한 Page Reload
  auth.selectOrganization(target.id)
  location.replace('/members')
}

function openOrganizationList() {
  if (switching.value || loggingOut.value) return

  location.replace('/spaces')
}

// 4. 로그아웃
async function logout() {
  if (loggingOut.value || switching.value) return

  loggingOut.value = true
  errorMessage.value = ''

  try {
    await requestLogout()
    auth.clearUser()
    workspace.clear()
    location.replace('/login')
  } catch {
    errorMessage.value = '로그아웃하지 못했습니다.'
  } finally {
    loggingOut.value = false
  }
}
</script>

<template>
  <!-- CSS: 로그인 화면에서는 공통 Header 미표시 -->
  <header v-if="route.path !== '/login' && auth.isAuthenticated" class="app-header">
    <!-- CSS: 로고 및 계정 정보 영역 -->
    <div class="app-container app-header__row">
      <a class="app-brand" href="/spaces" aria-label="Memberly 내 조직">
        <span class="app-brand__initial">M</span>ember<span class="app-brand__suffix">ly</span>
      </a>

      <div class="app-account">
        <span>{{ auth.username }}</span>
        <button class="text-action" type="button" :disabled="loggingOut || switching" @click="logout">
          {{ loggingOut ? '처리 중' : '로그아웃' }}
        </button>
      </div>
    </div>

    <!-- CSS: Mobile·Tablet·PC 공통 상단 메뉴 -->
    <div v-if="ready" class="app-menu">
      <nav class="app-container app-nav" aria-label="주요 메뉴">
        <RouterLink to="/members" class="app-nav__link"
          :class="{ 'app-nav__link--active': route.path === '/members' || (route.path.startsWith('/members/') && route.path !== '/members/new') }">
          회원 목록
        </RouterLink>
        <RouterLink to="/dashboard" class="app-nav__link" exact-active-class="app-nav__link--active">
          통계
        </RouterLink>
        <RouterLink v-if="workspace.owner" to="/members/new" class="app-nav__link"
          exact-active-class="app-nav__link--active">
          회원 등록
        </RouterLink>
        <RouterLink v-if="workspace.owner" to="/fields" class="app-nav__link"
          exact-active-class="app-nav__link--active">
          항목 설정
        </RouterLink>
        <RouterLink v-if="workspace.owner" to="/staff" class="app-nav__link" exact-active-class="app-nav__link--active">
          조직 관리
        </RouterLink>
      </nav>
    </div>
    <div v-if="errorMessage" class="app-container">
      <AppNotice :message="errorMessage" severity="error" />
    </div>
  </header>

  <!-- CSS: 로그인 화면은 기존 Layout 유지 -->
  <main :class="{ 'app-container app-content': route.path !== '/login' }">
    <!-- CSS: 메뉴 아래 조직 Dropdown 및 조직 목록 Button 배치 -->
    <div v-if="ready" class="organization-switch">
      <span id="current-organization-label" class="form-field__label">현재 조직</span>
      <div class="organization-switch__row">
        <Select class="organization-select" :model-value="currentOrgId" :options="organizationOptions"
          option-label="label" option-value="value" :pt="{ overlay: { class: 'organization-select-overlay' } }"
          aria-labelledby="current-organization-label" :loading="loadingOrganizations" :disabled="switching || loggingOut"
          @update:model-value="switchOrganization" />
        <Button type="button" severity="secondary" label="조직 목록" :disabled="switching || loggingOut"
          @click="openOrganizationList" />
      </div>
      <AppNotice :message="organizationError" severity="error" />
    </div>

    <RouterView :key="route.fullPath" />
  </main>
</template>
