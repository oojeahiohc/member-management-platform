<script setup>
import { onMounted, ref } from 'vue'

// 1. Props 및 Emit 선언
// 부모에게 전달받을 비활성화 대상 회원 이름
defineProps({
    memberName: {
        type: String,
        required: true
    }
})

// 부모에게 전달할 비활성화 확인 및 취소 이벤트
const emit = defineEmits(['confirm', 'cancel'])

// 2. Template Ref 및 Lifecycle 처리
// 실제 dialog DOM 요소 참조
const dialog = ref(null)

// DOM 연결 후 Modal을 열어 배경 조작 제한
onMounted(() => {
    dialog.value.showModal()
})
</script>
<!-- 3. 비활성화 확인 Modal Template -->
<template>

    <!-- Modal을 실제 DOM의 body 아래에 배치 -->
    <Teleport to="body">
        <!-- Esc 입력 시 기본 취소 동작을 막고 부모에게 cancel 이벤트 전달 -->
        <dialog ref="dialog" aria-labelledby="delete-title" @cancel.prevent="emit('cancel')">
            <h2 id="delete-title">회원 비활성화</h2>
            <!-- Props로 전달받은 회원 이름 출력 -->
            <p>{{ memberName }} 회원을 비활성화하시겠습니까?</p>
            <!-- 취소 Button에 기본 포커스를 지정하고 관련 이벤트 전달 -->
            <button type="button" autofocus @click="emit('cancel')">취소</button>
            <button type="button" @click="emit('confirm')">비활성화</button>
        </dialog>
    </Teleport>
</template>
