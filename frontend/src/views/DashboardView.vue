<script setup>
import { computed, onMounted, ref } from 'vue'
import { getMembers } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'

// 1. Store 및 Local State
const workspace = useWorkspace()

const members = ref([])
const selected = ref('')
const loading = ref(true)
const errorMessage = ref('')

// 2. 전체 활성 회원 조회
async function loadMembers() {
    loading.value = true
    errorMessage.value = ''

    try {
        // 회원 목록의 Filter와 관계없이 활성 회원만 조회
        const response = await getMembers(true)
        members.value = response.data
    } catch (error) {
        console.error(error)
        members.value = []
        errorMessage.value = '회원 통계를 불러오지 못했습니다.'
    } finally {
        loading.value = false
    }
}

// 3. 전체 회원 수 및 지역별 회원 수
const memberCount = computed(() => members.value.length)

const regions = computed(() => {
    return ['서울', '대구', '대전'].map(region => ({
        region,
        count: members.value.filter(member => member.region === region).length
    }))
})

// 4. 선택한 사용자 정의 항목
const field = computed(() => {
    return workspace.fields.find(field => String(field.id) === selected.value)
})

// 5. 선택한 항목의 입력값 추출
const values = computed(() => {
    return members.value
        .map(member => member.extra?.[selected.value])
        .filter(value => value != null && value !== '')
})

// 6. 미입력 회원 수
const missingCount = computed(() => {
    return memberCount.value - values.value.length
})

// 7. 숫자형 항목의 합계 및 평균
const numeric = computed(() => {
    return ['integer', 'decimal'].includes(field.value?.kind)
})

const total = computed(() => {
    if (!numeric.value) return null

    return values.value.reduce((sum, value) => sum + value, 0)
})

const average = computed(() => {
    if (!numeric.value || values.value.length === 0) return null

    return total.value / values.value.length
})

// 8. 선택형 항목의 선택지별 회원 수
const choiceCounts = computed(() => {
    if (field.value?.kind !== 'choice') return []

    return field.value.options.map(option => ({
        option,
        count: values.value.filter(value => value === option).length
    }))
})

// 9. Component Mount 시 회원 조회
onMounted(loadMembers)
</script>

<template>
    <h2>회원 통계</h2>
    <p v-if="loading">회원 통계를 불러오는 중입니다.</p>
    <p v-else-if="errorMessage" role="alert">{{ errorMessage }}</p>

    <section v-else>
        <!-- 10. 전체 활성 회원 및 지역별 통계 -->
        <h3>{{ workspace.profile?.organization }} · 활성 회원 {{ memberCount }}명</h3>
        <ul>
            <li v-for="item in regions" :key="item.region">
                {{ item.region }} {{ item.count }}명
            </li>
        </ul>

        <!-- 11. 분석할 사용자 정의 항목 선택 -->
        <label for="statistics-field">분석 항목</label>
        <select id="statistics-field" v-model="selected">
            <option value="">선택하세요</option>
            <option v-for="field in workspace.fields" :key="field.id" :value="String(field.id)">
                {{ field.label }}
            </option>
        </select>

        <!-- 12. 항목별 통계 -->
        <template v-if="field">
            <p>입력 {{ values.length }}명 · 미입력 {{ missingCount }}명</p>
            <!-- 숫자형 항목의 합계 및 평균 -->
            <p v-if="numeric && values.length">
                합계 {{ total.toFixed(2) }} · 평균 {{ average.toFixed(2) }}
            </p>
            <p v-else-if="numeric">입력된 값이 없습니다.</p>
            <!-- 선택형 항목의 선택지별 회원 수 -->
            <ul v-if="field.kind === 'choice'">
                <li v-for="item in choiceCounts" :key="item.option">
                    {{ item.option }} {{ item.count }}명
                </li>
            </ul>
        </template>
    </section>
</template>

<style scoped></style>