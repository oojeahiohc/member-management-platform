import { createRouter, createWebHistory } from 'vue-router'

// 1. View Component 불러오기

import MemberListView from '../views/MemberListView.vue'
import MemberCreateView from '../views/MemberCreateView.vue'
import MemberDetailView from '../views/MemberDetailView.vue'
import MemberEditView from '../views/MemberEditView.vue'
import NotFoundView from '../views/NotFoundView.vue'

// Router 생성 및 Route 설정
const router = createRouter({
    // Browser의 History API를 이용하여 URL 및 방문 기록 관리
    history: createWebHistory(),

    // URL 경로와 View Component 연결
    routes: [
        {
            // 기본 경로
            path: '/',
            redirect: '/members'
        },
        {
            // 회원 목록
            path: '/members',
            component: MemberListView
        },
        {
            // 회원 등록
            path: '/members/new',
            component: MemberCreateView
        },
        {
            // 회원 상세
            path: '/members/:id',
            component: MemberDetailView
        },
        {
            // 회원 수정
            path: '/members/:id/edit',
            component: MemberEditView
        },
        {
            // 정의되지 않은 URL
            path: '/:pathMatch(.*)*',
            component: NotFoundView
        }
    ]
})

export default router