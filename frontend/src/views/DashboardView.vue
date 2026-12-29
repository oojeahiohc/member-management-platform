<script setup>
import { computed, onMounted, ref } from 'vue'
import AppNotice from '../components/AppNotice.vue'
import { getMembers } from '../api/memberApi'
import { useWorkspace } from '../stores/workspace'
import { calculateStatistics, statisticLabels } from '../utils/fieldStatistics'
import { regionOptions } from '../utils/regions'

// 1. Workspace 및 Local State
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

// 3. 전체 및 지역별 회원 수
const memberCount = computed(() => members.value.length)

const regions = computed(() => {
    return regionOptions.map(region => ({
        region,
        count: members.value.filter(member => member.region === region).length
    }))
})

// CSS: 지역별 회원 비율을 막대 너비로 사용
function percentage(count) {
    return memberCount.value ? count / memberCount.value * 100 : 0
}

// 4. 통계 방식이 설정된 항목만 선택 가능
const enabledFields = computed(() => {
    return workspace.fields.filter(field => field.statistics?.length)
})

const field = computed(() => {
    return enabledFields.value.find(field => String(field.id) === selected.value)
})

// 5. 현재 항목의 통계를 계산
const result = computed(() => {
    return field.value ? calculateStatistics(members.value, field.value) : null
})

function enabled(key) {
    return field.value?.statistics.includes(key) ?? false
}

// 6. 관리자가 선택한 통계 Card만 생성
const summaryItems = computed(() => {
    if (!result.value) return []

    const items = []

    if (enabled('count')) {
        items.push(
            { key: 'entered', label: '입력', value: result.value.entered + '명' },
            { key: 'missing', label: '미입력', value: result.value.missing + '명' }
        )
    }

    for (const key of ['sum', 'average', 'min', 'max']) {
        if (enabled(key)) {
            const value = result.value[key]

            items.push({
                key,
                label: statisticLabels[key],
                value: value === null ? '-' : value.toFixed(2)
            })
        }
    }

    return items
})

onMounted(loadMembers)
</script>

<template>
    <section class="page-layout" aria-labelledby="dashboard-title">
        <h1 id="dashboard-title" class="page-title">회원 통계</h1>

        <AppNotice v-if="loading" message="회원 통계를 불러오는 중입니다." />
        <AppNotice v-else-if="errorMessage" :message="errorMessage" severity="error" />

        <template v-else>
            <!-- CSS: 전체 활성 회원 및 지역별 통계 -->
            <section class="surface-panel">
                <h2 class="panel-heading">활성 회원</h2>

                <div class="metric-tile">
                    <span class="metric-label">전체 활성 회원</span>
                    <strong class="metric-value">{{ memberCount }}명</strong>
                </div>

                <div class="stats-bars">
                    <div v-for="item in regions" :key="item.region" class="stats-bar">
                        <span>{{ item.region }}</span>

                        <div class="stats-bar__track" aria-hidden="true">
                            <div class="stats-bar__fill" :style="{ width: percentage(item.count) + '%' }"></div>
                        </div>

                        <span>{{ item.count }}명</span>
                    </div>
                </div>
            </section>

            <!-- CSS: 사용자 정의 항목별 통계 -->
            <section class="surface-panel">
                <h2 class="panel-heading">항목별 통계</h2>

                <div class="form-field">
                    <label class="form-field__label" for="statistics-field">분석 항목</label>
                    <select id="statistics-field" class="native-control" v-model="selected"
                        :disabled="!enabledFields.length">
                        <option value="">선택하세요</option>
                        <option v-for="item in enabledFields" :key="item.id" :value="String(item.id)">
                            {{ item.label }}
                        </option>
                    </select>
                </div>

                <AppNotice v-if="!enabledFields.length" message="통계가 설정된 항목이 없습니다." />

                <template v-if="field">
                    <!-- CSS: 설정한 통계만 표시 -->
                    <div v-if="summaryItems.length" class="summary-grid">
                        <div v-for="item in summaryItems" :key="item.key" class="metric-tile">
                            <span class="metric-label">{{ item.label }}</span>
                            <strong class="metric-value">{{ item.value }}</strong>
                        </div>
                    </div>

                    <!-- 선택형 항목의 선택지별 인원 -->
                    <div v-if="enabled('distribution')" class="stats-bars stats-bars--choices">
                        <div v-for="item in result.distribution" :key="item.option" class="stats-bar">
                            <span>{{ item.option }}</span>

                            <div class="stats-bar__track" aria-hidden="true">
                                <div class="stats-bar__fill"
                                    :style="{ width: percentage(item.count) + '%' }"></div>
                            </div>

                            <span>{{ item.count }}명</span>
                        </div>
                    </div>
                </template>
            </section>
        </template>
    </section>
</template>
