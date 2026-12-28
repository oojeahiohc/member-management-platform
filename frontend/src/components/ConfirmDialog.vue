<script setup>
import { onUnmounted } from 'vue'
import Dialog from 'primevue/dialog'
import Button from 'primevue/button'
import AppNotice from './AppNotice.vue'

// 1. 부모 Component에서 표시할 내용 전달
const props = defineProps({
    title: { type: String, required: true },
    message: { type: String, required: true },
    description: { type: String, default: '' },
    confirmText: { type: String, default: '확인' },
    severity: { type: String, default: 'danger' },
    busy: { type: Boolean, default: false },
    errorMessage: { type: String, default: '' }
})

const emit = defineEmits(['confirm', 'cancel'])

// v-if로 Dialog가 즉시 제거되어도 호출한 버튼으로 돌아간다.
const trigger = document.activeElement
onUnmounted(() => {
    if (trigger?.isConnected) trigger.focus()
})

// 2. 요청 중 Dialog 닫기 방지
function cancel() {
    if (!props.busy) {
        emit('cancel')
    }
}

function confirm() {
    if (!props.busy) {
        emit('confirm')
    }
}
</script>

<template>
    <Dialog :visible="true" class="app-dialog" modal :draggable="false"
        :header="title" :closable="!busy" :close-on-escape="!busy"
        @update:visible="value => { if (!value) cancel() }">

        <div class="dialog-form">
            <p class="dialog-copy">{{ message }}</p>
            <p v-if="description" class="dialog-copy">{{ description }}</p>

            <AppNotice :message="errorMessage" severity="error" />

            <div class="dialog-actions">
                <Button type="button" label="취소" severity="secondary"
                    :disabled="busy" autofocus @click="cancel" />
                <Button type="button" :label="confirmText" :severity="severity"
                    :loading="busy" :aria-busy="busy" :disabled="busy" @click="confirm" />
            </div>
        </div>
    </Dialog>
</template>
