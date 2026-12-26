<script setup>
import { ref } from 'vue'
import http from '../api/http'
import { useWorkspace } from '../stores/workspace'

// 1. Workspace Store 및 상태 선언
const workspace = useWorkspace()

const id = ref(null)
const draft = ref({})
const choices = ref('')

const message = ref('')
const busy = ref(false)

// 2. 신규 항목 또는 수정할 항목의 입력 상태 생성
function edit(field) {
    id.value = field?.id ?? null

    const nextPosition = Math.min(
        9999,
        Math.max(0, ...workspace.fields.map(item => item.position)) + 1
    )

    draft.value = {
        label: field?.label ?? '',
        kind: field?.kind ?? 'text',
        visible: field?.visible ?? true,
        required: field?.required ?? false,
        position: field?.position ?? nextPosition
    }

    // 선택지 배열을 줄바꿈 문자열로 변환
    choices.value = field?.options.join('\n') ?? ''
}

// 3. 항목 등록 및 수정
async function submit() {
    if (busy.value) return

    busy.value = true
    message.value = ''

    // 선택형 항목은 줄바꿈을 기준으로 선택지 배열 생성
    const options = draft.value.kind === 'choice'
        ? choices.value.split('\n').map(value => value.trim()).filter(Boolean)
        : []

    const body = {
        ...draft.value,
        options
    }

    try {
        if (id.value !== null) {
            // 기존 항목 수정
            await http.put('/fields/' + id.value, body)
        } else {
            // 신규 항목 등록
            await http.post('/fields', body)
        }

        await workspace.refresh()

        edit()

        message.value = '저장되었습니다.'
    } catch (error) {
        const detail = error.response?.data?.detail

        message.value = typeof detail === 'string'
            ? detail
            : '입력값과 연결 상태를 확인하세요.'
    } finally {
        busy.value = false
    }
}

// 4. 항목 보관
async function archive() {
    if (busy.value || id.value === null) return

    if (!confirm('항목을 보관하시겠습니까? 기존 회원 입력값은 유지됩니다.')) {
        return
    }

    busy.value = true
    message.value = ''

    try {
        // 실제 삭제가 아닌 archived 상태 변경
        await http.delete('/fields/' + id.value)

        await workspace.refresh()

        edit()

        message.value = '보관되었습니다.'
    } catch (error) {
        const detail = error.response?.data?.detail

        message.value = typeof detail === 'string'
            ? detail
            : '항목을 보관하지 못했습니다.'
    } finally {
        busy.value = false
    }
}

// 5. 신규 항목 입력 상태 초기화
edit()
</script>

<template>
    <section aria-labelledby="fields-title">
        <h2 id="fields-title">회원 항목 설정</h2>
        <!-- 현재 조직의 사용자 정의 항목 목록 -->
        <p v-if="!workspace.fields.length">
            등록된 사용자 정의 항목이 없습니다.
        </p>
        <table v-else>
            <thead>
                <tr>
                    <th scope="col">항목명</th>
                    <th scope="col">자료형</th>
                    <th scope="col">필수 여부</th>
                    <th scope="col">목록 표시</th>
                    <th scope="col">순서</th>
                    <th scope="col">관리</th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="field in workspace.fields" :key="field.id">
                    <td>{{ field.label }}</td>
                    <td>{{ field.kind }}</td>
                    <td>{{ field.required ? '필수' : '선택' }}</td>
                    <td>{{ field.visible ? '표시' : '숨김' }}</td>
                    <td>{{ field.position }}</td>
                    <td>
                        <button type="button" :disabled="busy" @click="edit(field)">
                            수정
                        </button>
                    </td>
                </tr>
            </tbody>
        </table>
        <!-- 항목 등록 및 수정 Form -->
        <form @submit.prevent="submit">
            <fieldset :disabled="busy">
                <legend>
                    {{ id !== null ? '항목 수정' : '항목 등록' }}
                </legend>
                <p>
                    <label for="field-label">항목명</label>
                    <input id="field-label" v-model.trim="draft.label" maxlength="50" required>
                </p>
                <p>
                    <label for="field-kind">자료형</label>
                    <!-- 기존 항목의 자료형 변경 방지 -->
                    <select id="field-kind" v-model="draft.kind" :disabled="id !== null">
                        <option value="text">문자열</option>
                        <option value="integer">정수</option>
                        <option value="decimal">소수</option>
                        <option value="choice">선택형</option>
                        <option value="date">날짜</option>
                    </select>
                </p>
                <!-- 선택형 자료형인 경우에만 선택지 입력 -->
                <p v-if="draft.kind === 'choice'">
                    <label for="field-options">
                        선택지(한 줄에 하나씩 입력)
                    </label>
                    <textarea id="field-options" v-model="choices" required></textarea>
                </p>
                <p>
                    <label for="field-position">표시 순서</label>
                    <input id="field-position" v-model.number="draft.position" type="number" min="0" max="9999" step="1"
                        required>
                </p>
                <p>
                    <label>
                        <input v-model="draft.required" type="checkbox">
                        필수 입력
                    </label>
                </p>
                <p>
                    <label>
                        <input v-model="draft.visible" type="checkbox">
                        회원 목록에 표시
                    </label>
                </p>
                <button type="submit">저장</button>
                <button type="button" @click="edit()">
                    초기화
                </button>
                <button v-if="id !== null" type="button" @click="archive">
                    보관
                </button>
            </fieldset>
        </form>
        <p v-if="message" role="status">{{ message }}</p>
    </section>
</template>