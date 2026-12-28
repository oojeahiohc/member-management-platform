import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/authStore'
import { useWorkspace } from '../stores/workspace'
import { getCurrentUser } from '../api/authApi'
import LoginView from '../views/LoginView.vue'
import SpacesView from '../views/SpacesView.vue'
import StaffView from '../views/StaffView.vue'
import MemberListView from '../views/MemberListView.vue'
import MemberCreateView from '../views/MemberCreateView.vue'
import MemberDetailView from '../views/MemberDetailView.vue'
import MemberEditView from '../views/MemberEditView.vue'
import NotFoundView from '../views/NotFoundView.vue'
import FieldsView from '../views/FieldsView.vue'
import DashboardView from '../views/DashboardView.vue'

// 1. Router 설정
const router = createRouter({
    history: createWebHistory(),

    routes: [
        {
            path: '/',
            redirect: '/spaces'
        },
        {
            path: '/login',
            component: LoginView
        },
        {
            path: '/spaces',
            component: SpacesView
        },
        {
            path: '/staff',
            component: StaffView,
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/members',
            component: MemberListView,
            meta: { requiresOrganization: true }
        },
        {
            path: '/members/new',
            component: MemberCreateView,
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/members/:id',
            component: MemberDetailView,
            meta: { requiresOrganization: true }
        },
        {
            path: '/members/:id/edit',
            component: MemberEditView,
            meta: { requiresOrganization: true, owner: true }
        },
        {
            path: '/fields',
            component: FieldsView,
            meta: {
                requiresOrganization: true,
                owner: true
            }
        },
        {
            path: '/:pathMatch(.*)*',
            component: NotFoundView
        }, {
            path: '/dashboard',
            component: DashboardView, 
            meta: { 
                requiresOrganization: true 
            }
        },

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