<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MemberForm from '../components/MemberForm.vue'

// 1. 현재 Route 및 Router 객체 가져오기
const route = useRoute()
const router = useRouter()

// 2. 수정 화면 확인을 위한 임시 회원 데이터
const members = [
    { id: 1, name: '홍길동', age: 28, gender: '남성', region: '대구' },
    { id: 2, name: '김철수', age: 31, gender: '남성', region: '대전' }
]

// 3. 수정할 회원 검색
const member = computed(() => {
    // 문자열로 전달받은 회원 번호를 숫자로 변환
    const id = Number(route.params.id)
    // 회원 번호와 일치하는 회원 객체 반환
    return members.find(member => member.id === id)
})

// 4. 수정 취소 처리
// 회원 상세 화면으로 이동
function cancelEdit() {
    router.push('/members/' + route.params.id)
}
</script>

<!-- 5. 회원 수정 Template -->
<template>
    <section aria-labelledby="member-edit-title">
        <h2 id="member-edit-title">회원 수정</h2>
        <!-- 현재 Route의 회원 번호 출력 -->
        <p>수정할 회원 번호: {{ route.params.id }}</p>
        <!-- 수정할 회원 객체를 Prop으로 전달하고 cancel 이벤트 처리 -->
        <MemberForm v-if="member" :member="member" @cancel="cancelEdit" />
        <!-- 해당 회원이 존재하지 않으면 안내 메시지 출력 -->
        <p v-else>회원을 찾을 수 없습니다.</p>
    </section>
</template>
