<script setup>
import { computed } from 'vue'
import ConfirmDialog from './ConfirmDialog.vue'

const props = defineProps({
    memberName: { type: String, required: true },
    active: { type: Boolean, default: false },
    busy: { type: Boolean, default: false },
    errorMessage: { type: String, default: '' }
})

const emit = defineEmits(['confirm', 'cancel'])

const actionText = computed(() => {
    return props.active ? '재활성화' : '비활성화'
})
</script>

<template>
    <ConfirmDialog :title="'회원 ' + actionText"
        :message="memberName + ' 회원을 ' + actionText + '하시겠습니까?'"
        :description="active ? '' : '회원 정보는 삭제되지 않으며 이후 재활성화할 수 있습니다.'"
        :confirm-text="actionText" :severity="active ? 'primary' : 'danger'"
        :busy="busy" :error-message="errorMessage"
        @cancel="emit('cancel')" @confirm="emit('confirm')" />
</template>
