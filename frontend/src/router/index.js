import { createRouter, createWebHistory } from 'vue-router'

import MemberListView from '../views/MemberListView.vue'
import MemberCreateView from '../views/MemberCreateView.vue'
import MemberDetailView from '../views/MemberDetailView.vue'
import MemberEditView from '../views/MemberEditView.vue'
import NotFoundView from '../views/NotFoundView.vue'
import LoginView from '../views/LoginView.vue'

import { useAuthStore } from '../stores/authStore'
import { getCurrentUser } from '../api/authApi'

// 1. Router 및 Route 설정
const router = createRouter({
    history: createWebHistory(),

    routes: [
        {
            path: '/login',
            component: LoginView
        },
        {
            path: '/',
            redirect: '/members'
        },
        {
            path: '/members',
            meta: { requiresAuth: true },
            component: MemberListView
        },
        {
            path: '/members/new',
            meta: { requiresAuth: true },
            component: MemberCreateView
        },
        {
            path: '/members/:id',
            meta: { requiresAuth: true },
            component: MemberDetailView
        },
        {
            path: '/members/:id/edit',
            meta: { requiresAuth: true },
            component: MemberEditView
        },
        {
            path: '/:pathMatch(.*)*',
            component: NotFoundView
        }
    ]
})

// 2. Navigation Guard
router.beforeEach(async to => {
    if (!to.meta.requiresAuth) {
        return
    }

    const auth = useAuthStore()

    try {
        // 인증이 필요한 화면 이동 시 Server에서 JWT 유효성 확인
        const response = await getCurrentUser()

        // Cookie가 유효하면 새로고침 이후에도 로그인 상태 및 CSRF Token 복원
        auth.setUser(response.data)
    } catch (error) {
        auth.clearUser()

        // 인증 실패와 Server 연결 오류 구분
        return {
            path: '/login',
            query: {
                redirect: to.path,
                ...(error.response?.status !== 401
                    ? { unavailable: '1' }
                    : {})
            }
        }
    }
})

export default router