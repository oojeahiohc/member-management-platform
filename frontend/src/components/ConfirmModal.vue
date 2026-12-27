<script setup>
import { computed } from 'vue'
import Dialog from 'primevue/dialog'
import Button from 'primevue/button'

const props = defineProps({
    memberName: { type: String, required: true },
    active: { type: Boolean, default: false }
})

const emit = defineEmits(['confirm', 'cancel'])

const actionText = computed(() => props.active ? '재활성화' : '비활성화')
</script>

<template>
    <Dialog :visible="true" class="app-dialog" modal :draggable="false" :header="'회원 ' + actionText"
        @update:visible="value => { if (!value) emit('cancel') }">
        <p class="dialog-copy">{{ memberName }} 회원을 {{ actionText }}하시겠습니까?</p>
        <p v-if="!active" class="dialog-copy">
            회원 정보는 삭제되지 않으며 이후 재활성화할 수 있습니다.
        </p>

        <div class="dialog-actions">
            <Button type="button" label="취소" severity="secondary" autofocus @click="emit('cancel')" />
            <Button type="button" :label="actionText" :severity="active ? 'primary' : 'danger'"
                @click="emit('confirm')" />
        </div>
    </Dialog>
</template>