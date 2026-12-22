<script setup>
// 1. 공통 회원 입력 Form 불러오기
import MemberForm from '../components/MemberForm.vue'
</script>

<!-- 2. 회원 등록 Template -->
<template>
    <section aria-labelledby="member-create-title">
        <h2 id="member-create-title">회원 등록</h2>
        <!-- member Prop을 전달하지 않으므로 등록 상태의 Form 표시 -->
        <MemberForm />
    </section>
</template>
