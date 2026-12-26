<script setup>
import { computed, onMounted, ref } from 'vue'

// 1. Props 및 Emit 선언
const props = defineProps({
    memberName: {
        type: String,
        required: true
    },

    active: {
        type: Boolean,
        default: false
    }
})

const emit = defineEmits(['confirm', 'cancel'])

// 2. 변경할 상태에 따른 문구 설정
const actionText = computed(() => {
    return props.active ? '재활성화' : '비활성화'
})

// 3. Template Ref 및 Lifecycle 처리
const dialog = ref(null)

onMounted(() => {
    dialog.value.showModal()
})
</script>

<template>
    <Teleport to="body">
        <dialog ref="dialog" aria-labelledby="status-title" @cancel.prevent="emit('cancel')">
            <h2 id="status-title">
                회원 {{ actionText }}
            </h2>
            <p>
                {{ memberName }} 회원을 {{ actionText }}하시겠습니까?
            </p>
            <button type="button" autofocus @click="emit('cancel')">
                취소
            </button>
            <button type="button" @click="emit('confirm')">
                {{ actionText }}
            </button>
        </dialog>
    </Teleport>
</template>