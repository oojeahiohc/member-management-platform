import { createRouter, createWebHistory } from 'vue-router'

// 1. View Component 불러오기

import MemberListView from '../views/MemberListView.vue'
import MemberCreateView from '../views/MemberCreateView.vue'
import MemberDetailView from '../views/MemberDetailView.vue'
import MemberEditView from '../views/MemberEditView.vue'
import NotFoundView from '../views/NotFoundView.vue'

// 2. Router 생성 및 Route 설정

const router = createRouter({
    // Browser의 History API를 이용하여 URL 및 방문 기록 관리
    history: createWebHistory(),

    // URL 경로와 View Component 연결
    routes: [
        {
            // 기본 경로에서 회원 목록으로 이동
            path: '/',
            redirect: '/members'
        },
        {
            path: '/members',
            component: MemberListView
        },
        {
            path: '/members/new',
            component: MemberCreateView
        },
        {
            // 회원 번호를 Route Parameter로 전달
            path: '/members/:id',
            component: MemberDetailView
        },
        {
            path: '/members/:id/edit',
            component: MemberEditView
        },
        {
            // 다른 Route와 일치하지 않는 URL 처리
            path: '/:pathMatch(.*)*',
            component: NotFoundView
        }
    ]
})

// 3. Router 객체 내보내기

export default router