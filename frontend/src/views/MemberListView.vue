<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import Button from 'primevue/button'
import Select from 'primevue/select'
import InputText from 'primevue/inputtext'
import { useMemberStore } from '../stores/memberStore'
import { useWorkspace } from '../stores/workspace'
import { useMemberSearch } from '../composables/useMemberSearch'
import MemberTable from '../components/MemberTable.vue'
import MemberCard from '../components/MemberCard.vue'
import ConfirmModal from '../components/ConfirmModal.vue'
import AppNotice from '../components/AppNotice.vue'

// 1. Store 및 Local State
const store = useMemberStore()
const workspace = useWorkspace()

const { members, activeFilter, memberCount, loading, errorMessage } = storeToRefs(store)

const statusErrorMessage = ref('')
const statusTarget = ref(null)
const changing = ref(false)

// 2. 표시할 사용자 정의 항목 및 Filter
const columns = computed(() => workspace.fields.filter(field => field.visible))

const statusOptions = [
    { label: '활성 회원', value: true },
    { label: '비활성 회원', value: false }
]

const searchOptions = computed(() => [
    { label: '번호', value: 'member_no' },
    { label: '이름', value: 'name' },
    { label: '등록일', value: 'registered_date' },
    ...columns.value.map(field => ({
        label: field.label,
        value: String(field.id)
    }))
])

// 3. 기존 검색·정렬·Pagination 연결
const { keyword, selected, descending, missingOnly, page, matches, pages, pagedMembers } = useMemberSearch(members, columns)
const results = ref(null)

async function changePage(target) {
    page.value = target
    await nextTick()
    results.value?.focus({ preventScroll: true })
    results.value?.scrollIntoView({ block: 'start' })
}

watch(activeFilter, () => {
    page.value = 1
    statusErrorMessage.value = ''
})

// 4. 활성화 상태 변경 대상 선택
function selectTarget(member) {
    if (!workspace.owner || changing.value) return

    statusErrorMessage.value = ''
    statusTarget.value = {
        member,
        active: !member.active
    }
}

// 5. 기존 회원 상태 변경 API 사용
async function changeStatus() {
    if (!workspace.owner || !statusTarget.value || changing.value) return

    const { member, active } = statusTarget.value
    statusErrorMessage.value = ''
    changing.value = true

    try {
        await store.changeMemberStatus(member.member_id, active)
        statusTarget.value = null
    } catch (error) {
        console.error(error)
        statusErrorMessage.value = active
            ? '회원을 재활성화하지 못했습니다.'
            : '회원을 비활성화하지 못했습니다.'
    } finally {
        changing.value = false
    }
}

onMounted(() => store.loadMembers())
</script>

<template>
    <section class="page-layout" aria-labelledby="member-list-title">
        <!-- CSS: 화면 제목 및 회원 등록 Button -->
        <div class="page-heading">
            <h1 id="member-list-title" class="page-title">회원 목록</h1>
            <RouterLink v-if="workspace.owner" to="/members/new" custom v-slot="{ navigate }">
                <Button type="button" icon="pi pi-plus" label="회원 등록" @click="navigate" />
            </RouterLink>
        </div>

        <div class="surface-panel">
            <!-- CSS: 화면 너비에 따라 Filter 자동 줄 바꿈 -->
            <div class="member-filters">
                <div class="form-field member-filter">
                    <span class="form-field__label" id="member-status-label">회원 상태</span>
                    <Select input-id="member-status" aria-labelledby="member-status-label"
                        v-model="activeFilter" :options="statusOptions"
                        option-label="label" option-value="value" fluid :disabled="loading || changing"
                        @change="store.loadMembers()" />
                </div>
                <div class="form-field member-filter">
                    <span class="form-field__label" id="search-field-label">검색·정렬 기준</span>
                    <Select input-id="search-field" aria-labelledby="search-field-label"
                        v-model="selected" :options="searchOptions" option-label="label"
                        option-value="value" fluid />
                </div>
                <div class="form-field member-filter member-filter--search">
                    <label class="form-field__label" for="member-search">검색어</label>
                    <div class="member-search-row">
                        <InputText id="member-search" v-model="keyword" type="search" placeholder="검색어 입력"
                            :disabled="missingOnly" />
                        <button class="tint-button" type="button" @click="descending = !descending"
                            :aria-label="descending ? '현재 내림차순, 오름차순으로 변경' : '현재 오름차순, 내림차순으로 변경'">
                            {{ descending ? '내림차순' : '오름차순' }}
                        </button>
                    </div>
                </div>
            </div>
            <div class="checkbox-row">
                <label class="checkbox-label">
                    <input v-model="missingOnly" type="checkbox">
                    미입력만 보기
                </label>
            </div>

            <!-- 6. 조회 상태 및 오류 표시 -->
            <AppNotice v-if="loading" message="회원 목록을 불러오는 중입니다." />

            <AppNotice v-else-if="errorMessage" :message="errorMessage" severity="error" />

            <AppNotice v-else-if="members.length === 0"
                :message="activeFilter ? '활성 회원이 없습니다.' : '비활성 회원이 없습니다.'" />

            <AppNotice v-else-if="matches.length === 0"
                :message="missingOnly ? '미입력 회원이 없습니다.' : '검색 결과가 없습니다.'" />

            <div v-else ref="results" class="member-results" tabindex="-1" role="region"
                :aria-label="'회원 검색 결과 ' + pages + '페이지 중 ' + page + '페이지'">
                <!-- CSS: Tablet·PC Table -->
                <div class="member-table-view">
                    <MemberTable :members="pagedMembers" :columns="columns" :owner="workspace.owner"
                        :changing="changing" @status="selectTarget" />
                </div>

                <!-- CSS: Mobile Card -->
                <div class="member-cards">
                    <MemberCard v-for="member in pagedMembers" :key="member.member_id" :member="member"
                        :columns="columns" :owner="workspace.owner" :changing="changing" @status="selectTarget" />
                </div>
            </div>

            <!-- 7. 공통 Pagination -->
            <div v-if="!loading && !errorMessage" class="member-pagination">
                <p>
                    {{ activeFilter ? '활성 회원' : '비활성 회원' }} {{ memberCount }}명
                    · 검색 결과 {{ matches.length }}명
                </p>
                <nav v-if="pages > 1" class="action-row" aria-label="회원 목록 페이지">
                    <Button type="button" label="이전" severity="secondary" :disabled="page === 1 || changing"
                        @click="changePage(page - 1)" />
                    <span>{{ page }} / {{ pages }}</span>
                    <Button type="button" label="다음" severity="secondary" :disabled="page === pages || changing"
                        @click="changePage(page + 1)" />
                </nav>
            </div>
        </div>

        <!-- 8. 회원 상태 변경 확인 Modal -->
        <ConfirmModal v-if="workspace.owner && statusTarget" :member-name="statusTarget.member.name"
            :active="statusTarget.active" :busy="changing" :error-message="statusErrorMessage"
            @cancel="statusTarget = null" @confirm="changeStatus" />
    </section>
</template>
