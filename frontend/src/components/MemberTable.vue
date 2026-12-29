<script setup>
import MemberActions from './MemberActions.vue'

// 부모 Component로부터 회원 목록과 표시할 항목 전달
defineProps({
    members: { type: Array, required: true },
    columns: { type: Array, required: true },
    owner: { type: Boolean, default: false },
    changing: { type: Boolean, default: false }
})

const emit = defineEmits(['status'])
</script>

<template>
    <!-- CSS: 항목이 많으면 Table 영역만 가로 Scroll -->
    <div class="member-table-wrap" role="region" tabindex="0" aria-label="회원 목록 표 영역">
        <table class="member-table" aria-label="회원 목록">
            <thead>
                <tr>
                    <th scope="col" class="numeric">번호</th>
                    <th scope="col">이름</th>
                    <th scope="col" class="numeric">나이</th>
                    <th scope="col">성별</th>
                    <th scope="col">지역</th>
                    <th scope="col">등록일</th>
                    <th v-for="field in columns" :key="field.id" scope="col"
                        :class="{ numeric: ['integer', 'decimal'].includes(field.kind) }">
                        {{ field.label }}
                    </th>
                    <th v-if="owner" scope="col">관리</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="member in members" :key="member.member_id">
                    <td class="numeric">{{ member.member_no }}</td>
                    <td>
                        <RouterLink class="text-link" :to="'/members/' + member.member_id">
                            {{ member.name }}
                        </RouterLink>
                    </td>
                    <td class="numeric">{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <td>{{ member.registered_date ?? '-' }}</td>
                    <td v-for="field in columns" :key="field.id"
                        :class="{ numeric: ['integer', 'decimal'].includes(field.kind) }">
                        {{ member.extra?.[field.id] ?? '-' }}
                    </td>
                    <td v-if="owner">
                        <MemberActions :member="member" :changing="changing" @status="emit('status', $event)" />
                    </td>
                </tr>
            </tbody>
        </table>
    </div>
</template>
