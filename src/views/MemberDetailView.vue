<script setup>
import { useRoute } from 'vue-router'

// 1. 현재 Route 정보 가져오기
const route = useRoute()
</script>

<!-- 2. 회원 상세 Template -->
<template>
    <article>
        <h2>회원 상세</h2>
        <!-- URL에서 전달받은 회원 번호 출력 -->
        <p>회원 번호: {{ route.params.id }}</p>
        <!-- 현재 회원 번호를 이용하여 수정 화면 URL 생성 -->
        <RouterLink :to="'/members/' + route.params.id + '/edit'">수정</RouterLink>
    </article>
</template>
F