<script setup>
// 1. Props 및 Emit 선언

// 부모에게 전달받을 회원 목록
defineProps({
    members: {
        type: Array,
        required: true
    }
})

// 부모에게 전달할 수정 및 삭제 이벤트
const emit = defineEmits(['edit', 'delete'])
</script>
<!-- 2. 회원 목록 Template -->
<template>
    <!-- 검색 결과가 없으면 안내 메시지 출력 -->
    <p v-if="members.length ===0">검색 결과가 없습니다.</p>

    <table v-else>
        <caption>회원 목록</caption>
        <thead>
            <tr>
                <th scope="col">번호</th>
                <th scope="col">회원 이름</th>
                <th scope="col">나이</th>
                <th scope="col">성별</th>
                <th scope="col">지역</th>
                <th scope="col">관리</th>
            </tr>
        </thead>
        <tbody>
            <!-- Props로 전달받은 회원 목록 반복 출력 -->
            <tr v-for="member in members" :key="member.id">
                <td>{{ member.id }}</td>
                <td>{{ member.name }}</td>
                <td>{{ member.age }}</td>
                <td>{{ member.gender }}</td>
                <td>{{ member.region }}</td>
                <td>
                    <!-- 수정 이벤트와 회원 객체를 부모에게 전달 -->
                    <button type="button" @click="emit('edit', member)">수정</button>
                </td>
                <td>
                    <!-- 삭제 이벤트와 회원 번호를 부모에게 전달 -->
                    <button type="button" @click="emit('delete', member.id)">삭제</button>
                </td>
            </tr>
        </tbody>
    </table>
</template>