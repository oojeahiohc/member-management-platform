<script setup>
import MemberActions from './MemberActions.vue'

defineProps({
    member: { type: Object, required: true },
    columns: { type: Array, required: true },
    owner: { type: Boolean, default: false },
    changing: { type: Boolean, default: false }
})

const emit = defineEmits(['status'])
</script>

<template>
    <article class="member-card">
        <!-- CSS: 이름과 기본 정보를 가로 배치 -->
        <div class="member-card__heading">
            <RouterLink class="text-link" :to="'/members/' + member.member_id">
                {{ member.name }}
            </RouterLink>
            <span class="member-card__meta">
                {{ member.region }} | {{ member.age }}세 | {{ member.gender }}
            </span>
        </div>

        <!-- CSS: 항목이 많아지면 자동 줄 바꿈 -->
        <dl class="member-card__fields">
            <div>
                <dt>등록일</dt>
                <dd>{{ member.registered_date ?? '-' }}</dd>
            </div>
            <div v-for="field in columns" :key="field.id">
                <dt>{{ field.label }}</dt>
                <dd>{{ member.extra?.[field.id] ?? '-' }}</dd>
            </div>
        </dl>

        <MemberActions v-if="owner" :member="member" :changing="changing" @status="emit('status', $event)" />
    </article>
</template>
