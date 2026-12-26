<script setup>
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'

import { useMemberStore } from '../stores/memberStore'
import { useWorkspace } from '../stores/workspace'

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

const keyword = ref('')
const statusErrorMessage = ref('')

const statusTarget = ref(null)
const changing = ref(false)

// 2. 목록에 표시할 사용자 정의 항목
const columns = computed(() => {
    return workspace.fields.filter(field => field.visible)
})

// 3. 회원 이름 검색
const filteredMembers = computed(() => {
    const value = keyword.value.trim()

    if (value === '') {
        return members.value
    }

    return members.value.filter(member => {
        return member.name.includes(value)
    })
})

// 4. 활성화 상태 변경 대상 선택
function selectTarget(member) {
    if (!workspace.owner || changing.value) return

    statusTarget.value = {
        member,
        active: !member.active
    }
}

// 5. 회원 활성화 상태 변경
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
        await store.changeMemberStatus(
            member.member_id,
            active
        )
    } catch (error) {
        console.error(error)

        statusErrorMessage.value = active
            ? '회원을 재활성화하지 못했습니다.'
            : '회원을 비활성화하지 못했습니다.'
    } finally {
        changing.value = false
    }
}

// 6. Component Mount 시 회원 목록 조회
onMounted(() => store.loadMembers())
</script>

<template>
    <BasePanel aria-labelledby="member-list-title">

        <template #header>
            <h2 id="member-list-title">회원 목록</h2>
        </template>

        <!-- 7. 회원 활성화 상태 Filter -->
        <p>
            <label for="member-status">회원 상태</label>

            <select id="member-status" v-model="activeFilter" :disabled="loading || changing"
                @change="store.loadMembers()">
                <option :value="true">활성 회원</option>
                <option :value="false">비활성 회원</option>
            </select>
        </p>

        <!-- 8. 회원 이름 검색 -->
        <p>
            <label for="member-search">이름 검색</label>

            <input id="member-search" v-model="keyword" type="search">
        </p>

        <!-- 9. 조회 및 상태 변경 오류 표시 -->
        <p v-if="statusErrorMessage" role="alert">
            {{ statusErrorMessage }}
        </p>

        <p v-if="loading">
            회원 목록을 불러오는 중입니다.
        </p>

        <p v-else-if="errorMessage" role="alert">
            {{ errorMessage }}
        </p>

        <p v-else-if="members.length === 0">
            {{ activeFilter ? '활성 회원이 없습니다.' : '비활성 회원이 없습니다.' }}
        </p>

        <p v-else-if="filteredMembers.length === 0">
            검색 결과가 없습니다.
        </p>

        <!-- 10. 회원 목록 Table -->
        <table v-else>
            <caption>회원 목록</caption>
            <thead>
                <tr>
                    <th scope="col">번호</th>
                    <th scope="col">이름</th>
                    <th scope="col">나이</th>
                    <th scope="col">성별</th>
                    <th scope="col">지역</th>
                    <!-- 사용자 정의 Column 생성 -->
                    <th v-for="field in columns" :key="field.id" scope="col">
                        {{ field.label }}
                    </th>
                    <!-- owner에게만 관리 Column 표시 -->
                    <th v-if="workspace.owner" scope="col">
                        관리
                    </th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="member in filteredMembers" :key="member.member_id">
                    <td>{{ member.member_id }}</td>
                    <td>
                        <RouterLink :to="'/members/' + member.member_id">
                            {{ member.name }}
                        </RouterLink>
                    </td>
                    <td>{{ member.age }}</td>
                    <td>{{ member.gender }}</td>
                    <td>{{ member.region }}</td>
                    <!-- 사용자 정의 항목의 입력값 표시 -->
                    <!-- 미입력 값과 숫자 0 구분 -->
                    <td v-for="field in columns" :key="field.id">
                        {{ member.extra?.[field.id] ?? '-' }}
                    </td>
                    <!-- 조직 관리자만 회원 수정 및 상태 변경 가능 -->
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
        <!-- 11. 현재 조회 조건의 회원 수 -->
        <template #footer>
            <p v-if="!loading && !errorMessage">
                {{ activeFilter ? '활성 회원' : '비활성 회원' }}
                {{ memberCount }}명
            </p>
        </template>
    </BasePanel>
    <!-- 12. 회원 상태 변경 확인 Modal -->
    <ConfirmModal v-if="workspace.owner && statusTarget" :member-name="statusTarget.member.name"
        :active="statusTarget.active" @cancel="statusTarget = null" @confirm="changeStatus" />
</template>