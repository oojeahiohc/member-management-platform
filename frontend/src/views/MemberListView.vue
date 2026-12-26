<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useMemberStore } from '../stores/memberStore'
import { useWorkspace } from '../stores/workspace'
import { useMemberSearch } from '../composables/useMemberSearch'
import BasePanel from '../components/BasePanel.vue'
import ConfirmModal from '../components/ConfirmModal.vue'

// 1. Store 및 Local State
const store = useMemberStore()
const workspace = useWorkspace()

const {
    members,
    activeFilter,
    memberCount,
    loading,
    errorMessage
} = storeToRefs(store)

const statusErrorMessage = ref('')
const statusTarget = ref(null)
const changing = ref(false)

// 2. 목록에 표시할 사용자 정의 항목
const columns = computed(() => {
    return workspace.fields.filter(field => field.visible)
})

// 3. 검색, 정렬 및 Pagination Composable 연결
const {
    keyword,
    selected,
    descending,
    page,
    matches,
    pages,
    pagedMembers
} = useMemberSearch(members, columns)

// 4. 활성화 상태 Filter 변경 시 첫 페이지로 이동
watch(activeFilter, () => {
    page.value = 1
    statusErrorMessage.value = ''
})

// 5. 활성화 상태 변경 대상 선택
function selectTarget(member) {
    if (!workspace.owner || changing.value) return

    statusTarget.value = {
        member,
        active: !member.active
    }
}

// 6. 회원 활성화 상태 변경
async function changeStatus() {
    if (
        !workspace.owner ||
        !statusTarget.value ||
        changing.value
    ) {
        return
    }

    const { member, active } = statusTarget.value

    statusTarget.value = null
    statusErrorMessage.value = ''
    changing.value = true

    try {
        await store.changeMemberStatus(member.member_id, active)
    } catch (error) {
        console.error(error)

        statusErrorMessage.value = active
            ? '회원을 재활성화하지 못했습니다.'
            : '회원을 비활성화하지 못했습니다.'
    } finally {
        changing.value = false
    }
}

// 7. Component Mount 시 회원 목록 조회
onMounted(() => store.loadMembers())
</script>

<template>
    <BasePanel aria-labelledby="member-list-title">
        <template #header>
            <h2 id="member-list-title">회원 목록</h2>
        </template>

        <!-- 8. 회원 활성화 상태 Filter -->
        <p>
            <label for="member-status">회원 상태</label>
            <select id="member-status" v-model="activeFilter" :disabled="loading || changing"
                @change="store.loadMembers()">
                <option :value="true">활성 회원</option>
                <option :value="false">비활성 회원</option>
            </select>
        </p>

        <!-- 9. 검색 및 정렬 기준 선택 -->
        <p>
            <label for="search-field">검색 · 정렬 기준</label>
            <select id="search-field" v-model="selected">
                <option value="name">이름</option>
                <option v-for="field in columns" :key="field.id" :value="String(field.id)">
                    {{ field.label }}
                </option>
            </select>

            <button type="button" @click="descending = !descending">
                {{ descending ? '내림차순' : '오름차순' }}
            </button>
        </p>

        <!-- 10. 검색어 입력 -->
        <p>
            <label for="member-search">검색어</label>
            <input id="member-search" v-model="keyword" type="search">
        </p>

        <!-- 11. 조회 및 상태 변경 오류 표시 -->
        <p v-if="statusErrorMessage" role="alert">{{ statusErrorMessage }}</p>
        <p v-if="loading">회원 목록을 불러오는 중입니다.</p>
        <p v-else-if="errorMessage" role="alert">{{ errorMessage }}</p>
        <p v-else-if="members.length === 0">
            {{ activeFilter ? '활성 회원이 없습니다.' : '비활성 회원이 없습니다.' }}
        </p>
        <p v-else-if="matches.length === 0">검색 결과가 없습니다.</p>

        <!-- 12. 현재 페이지의 회원 목록 표시 -->
        <table v-else>
            <caption>회원 목록</caption>
            <thead>
                <tr>
                    <th scope="col">번호</th>
                    <th scope="col">이름</th>
                    <th scope="col">나이</th>
                    <th scope="col">성별</th>
                    <th scope="col">지역</th>
                    <!-- 사용자 정의 Column -->
                    <th v-for="field in columns" :key="field.id" scope="col">
                        {{ field.label }}
                    </th>
                    <th v-if="workspace.owner" scope="col">관리</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="member in pagedMembers" :key="member.member_id">
                    <td>{{ member.member_id }}</td>
                    <td>
                        <RouterLink :to="'/members/' + member.member_id">
                            {{ member.name }}
                        </RouterLink>
                    </td>
                    <td>{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <td v-for="field in columns" :key="field.id">
                        {{ member.extra?.[field.id] ?? '-' }}
                    </td>
                    <td v-if="workspace.owner">
                        <RouterLink :to="'/members/' + member.member_id + '/edit'">
                            수정
                        </RouterLink>
                        <button type="button" :disabled="changing" @click="selectTarget(member)">
                            {{ member.active ? '비활성화' : '재활성화' }}
                        </button>
                    </td>
                </tr>
            </tbody>
        </table>

        <!-- 13. 현재 조회 조건의 회원 수 및 Pagination -->
        <template #footer>
            <div v-if="!loading && !errorMessage">
                <p>
                    {{ activeFilter ? '활성 회원' : '비활성 회원' }} {{ memberCount }}명
                    · 검색 결과 {{ matches.length }}명
                </p>
                <nav v-if="pages > 1" aria-label="회원 목록 페이지">
                    <button type="button" :disabled="page === 1 || changing" @click="page--">
                        이전
                    </button>
                    {{ page }} / {{ pages }}
                    <button type="button" :disabled="page === pages || changing" @click="page++">
                        다음
                    </button>
                </nav>
            </div>
        </template>
    </BasePanel>
    <!-- 14. 회원 상태 변경 확인 Modal -->
    <ConfirmModal v-if="workspace.owner && statusTarget" :member-name="statusTarget.member.name"
        :active="statusTarget.active" @cancel="statusTarget = null" @confirm="changeStatus" />
</template>