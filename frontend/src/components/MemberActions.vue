<script setup>
defineProps({
    member: { type: Object, required: true },
    changing: { type: Boolean, default: false }
})

const emit = defineEmits(['status'])
</script>

<template>
    <div class="member-actions">
        <RouterLink class="text-link" :to="'/members/' + member.member_id + '/edit'">
            수정
        </RouterLink>
        <button class="text-action" type="button" :disabled="changing" @click="emit('status', member)">
            {{ member.active ? '비활성화' : '재활성화' }}
        </button>
    </div>
</template>