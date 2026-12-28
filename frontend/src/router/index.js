import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/authStore'
import { useWorkspace } from '../stores/workspace'
import { getCurrentUser } from '../api/authApi'

// 1. Router 설정
// 각 화면은 해당 경로에 처음 접근할 때 불러옵니다.
const router = createRouter({
    history: createWebHistory(),

    routes: [
        {
            path: '/',
            redirect: '/spaces'
        },
        {
            path: '/login',
            component: () => import('../views/LoginView.vue')
        },
        {
            path: '/spaces',
            component: () => import('../views/SpacesView.vue')
        },
        {
            path: '/staff',
            component: () => import('../views/StaffView.vue'),
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/members',
            component: () => import('../views/MemberListView.vue'),
            meta: { requiresOrganization: true }
        },
        {
            path: '/members/new',
            component: () => import('../views/MemberCreateView.vue'),
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/members/:id',
            component: () => import('../views/MemberDetailView.vue'),
            meta: { requiresOrganization: true }
        },
        {
            path: '/members/:id/edit',
            component: () => import('../views/MemberEditView.vue'),
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/fields',
            component: () => import('../views/FieldsView.vue'),
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/:pathMatch(.*)*',
            component: () => import('../views/NotFoundView.vue')
        },
        {
            path: '/dashboard',
            component: () => import('../views/DashboardView.vue'),
            meta: { requiresOrganization: true }
        }
    ]
})

// 2. Navigation Guard
router.beforeEach(async to => {
    const auth = useAuthStore()
    const workspace = useWorkspace()

    // Server에서 JWT 유효성 확인 및 인증 상태 복원
    try {
        const { data } = await getCurrentUser()

        auth.setUser(data)
    } catch (error) {
        auth.clearUser()
        workspace.clear()

        if (to.path === '/login') return true

        return {
            path: '/login',
            query: error.response?.status === 401
                ? {}
                : { unavailable: '1' }
        }
    }

    // 이미 로그인한 경우 내 조직 화면으로 이동
    if (to.path === '/login') {
        return '/spaces'
    }

    // 내 조직 화면에서 기존 조직 선택 상태 제거
    if (to.path === '/spaces') {
        auth.clearOrganization()
        workspace.clear()

        return true
    }

    // 조직 선택이 필요하지 않은 화면
    if (!to.meta.requiresOrganization) {
        return true
    }

    // 조직 미선택 여부 검사
    if (!sessionStorage.getItem('orgId')) {
        workspace.clear()

        return '/spaces'
    }

    // 현재 조직의 접근 권한 및 항목 조회
    try {
        await workspace.refresh()
    } catch (error) {
        if (error.response?.status === 401) {
            return false
        }

        auth.clearOrganization()
        workspace.clear()

        return {
            path: '/spaces',
            query: { organizationUnavailable: '1' }
        }
    }

    // 조직 관리자 권한 검사
    if (to.meta.owner && !workspace.owner) {
        return '/members'
    }

    return true
})

export default router
