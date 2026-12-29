<script setup>
import { computed } from 'vue'

const props = defineProps({
    member: { type: Object, required: true },
    changing: { type: Boolean, default: false }
})

const emit = defineEmits(['status'])
const target = computed(() => props.member.name + ' 회원 ' + props.member.member_no + '번')
const statusLabel = computed(() => props.member.active ? '비활성화' : '재활성화')
</script>

<template>
    <div class="member-actions">
        <RouterLink class="text-link" :to="'/members/' + member.member_id + '/edit'"
            :aria-label="target + ' 수정'">
            수정
        </RouterLink>
        <button class="text-action" type="button" :disabled="changing" @click="emit('status', member)"
            :aria-label="target + ' ' + statusLabel">
            {{ statusLabel }}
        </button>
    </div>
</template>
