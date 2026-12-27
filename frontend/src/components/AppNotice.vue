<script setup>
defineProps({
    message: {
        type: String,
        default: ''
    },
    severity: {
        type: String,
        default: 'info'
    }
})
</script>

<template>
    <p v-if="message" class="app-notice" :class="'app-notice--' + severity"
        :role="severity === 'error' ? 'alert' : 'status'">
        {{ message }}
    </p>
</template>
