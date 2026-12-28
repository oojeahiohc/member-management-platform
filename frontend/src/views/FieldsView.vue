<script setup>
import { computed, ref, watch } from 'vue'
import { availableStatistics, statisticLabels } from '../utils/fieldStatistics'
import Button from 'primevue/button'
import Dialog from 'primevue/dialog'
import AppNotice from '../components/AppNotice.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import http from '../api/http'
import { useWorkspace } from '../stores/workspace'
import { errorText } from '../utils/apiError'

// 1. Workspace 및 화면 상태
const workspace = useWorkspace()

const id = ref(null)
const savedLabel = ref('')
const draft = ref({})
const choices = ref('')

const busy = ref(false)
const dialogOpen = ref(false)
const archiveOpen = ref(false)

const message = ref('')
const severity = ref('info')
const dialogMessage = ref('')
const archiveMessage = ref('')

const kinds = {
    text: '문자열',
    integer: '정수',
    decimal: '소수',
    choice: '선택형',
    date: '날짜'
}

// 자료형에 맞는 통계 방식만 표시
const statisticOptions = computed(() => availableStatistics(draft.value.kind))

// 신규 항목의 자료형 변경 시 허용되지 않는 통계 설정 제거
watch(
    () => draft.value.kind,
    kind => {
        draft.value.statistics = (draft.value.statistics ?? [])
            .filter(key => availableStatistics(kind).includes(key))
    },
    { flush: 'sync' }
)

function showMessage(text, type) {
    message.value = text
    severity.value = type
}

// 2. 항목 등록 및 수정 Dialog
function edit(field) {
    if (busy.value) return

    id.value = field?.id ?? null
    savedLabel.value = field?.label ?? ''

    const nextPosition = Math.min(
        9999,
        Math.max(0, ...workspace.fields.map(item => item.position)) + 1
    )

    draft.value = {
        label: savedLabel.value,
        kind: field?.kind ?? 'text',
        visible: field?.visible ?? true,
        required: field?.required ?? false,
        position: field?.position ?? nextPosition,
        // 기존 값 복사 및 신규 항목의 통계 제외
        statistics: [...(field?.statistics ?? [])]
    }

    choices.value = field?.options?.join('\n') ?? ''
    dialogMessage.value = ''
    dialogOpen.value = true
}

// 3. 변경 후 최신 항목 목록 조회
async function refreshAfterChange(text) {
    try {
        await workspace.refresh()
        showMessage(text, 'success')
    } catch {
        showMessage('요청은 완료되었지만 목록을 갱신하지 못했습니다. 화면을 새로 고침하세요.', 'warning')
    }
}

// 4. 항목 등록 및 수정
async function submit() {
    if (busy.value) return

    dialogMessage.value = ''

    const options = draft.value.kind === 'choice'
        ? choices.value.split('\n').map(value => value.trim()).filter(Boolean)
        : []

    if (!draft.value.label.trim()) {
        dialogMessage.value = '항목명을 입력하세요.'
        return
    }

    if (draft.value.kind === 'choice' && !options.length) {
        dialogMessage.value = '선택지를 입력하세요.'
        return
    }

    busy.value = true
    message.value = ''

    const body = {
        ...draft.value,
        label: draft.value.label.trim(),
        options
    }

    try {
        if (id.value !== null) {
            await http.put('/fields/' + id.value, body)
        } else {
            await http.post('/fields', body)
        }

        dialogOpen.value = false

        // 저장 성공과 목록 갱신 실패 구분
        await refreshAfterChange('저장되었습니다.')
    } catch (error) {
        dialogMessage.value = errorText(error, '입력값과 연결 상태를 확인하세요.')
    } finally {
        busy.value = false
    }
}

// 5. 항목 보관 확인 Dialog
function openArchive() {
    if (busy.value || id.value === null) return

    dialogOpen.value = false
    archiveMessage.value = ''
    archiveOpen.value = true
}

function cancelArchive() {
    if (busy.value) return

    archiveOpen.value = false
    dialogOpen.value = true
}

// 6. 항목 보관
async function archive() {
    if (busy.value || !archiveOpen.value || id.value === null) return

    busy.value = true
    archiveMessage.value = ''

    try {
        await http.delete('/fields/' + id.value)

        archiveOpen.value = false

        await refreshAfterChange('보관되었습니다.')
    } catch (error) {
        archiveMessage.value = errorText(error, '항목을 보관하지 못했습니다.')
    } finally {
        busy.value = false
    }
}
</script>

<template>
    <section class="page-layout" aria-labelledby="fields-title">
        <div class="page-heading">
            <h1 id="fields-title" class="page-title">항목 설정</h1>
            <Button type="button" label="항목 추가" icon="pi pi-plus"
                :disabled="busy" @click="edit()" />
        </div>

        <AppNotice :message="message" :severity="severity" />

        <!-- CSS: 사용자 정의 항목 목록 -->
        <section class="surface-panel">
            <h2 class="panel-heading">사용자 정의 항목</h2>

            <AppNotice v-if="!workspace.fields.length" message="등록된 사용자 정의 항목이 없습니다." />

            <div v-else class="settings-list">
                <article v-for="field in workspace.fields" :key="field.id" class="settings-item">
                    <div class="settings-item__body">
                        <strong>{{ field.label }}</strong>

                        <div class="settings-item__meta">
                            <span>{{ kinds[field.kind] }}</span>
                            <span>{{ field.required ? '필수' : '선택' }}</span>
                            <span>{{ field.visible ? '목록 표시' : '목록 숨김' }}</span>
                            <span>순서 {{ field.position }}</span>
                            <span>{{ field.statistics?.length ? '통계 사용' : '통계 제외' }}</span>
                        </div>
                    </div>

                    <Button type="button" label="수정" severity="secondary" :aria-label="field.label + ' 항목 수정'"
                        :disabled="busy" @click="edit(field)" />
                </article>
            </div>
        </section>
    </section>

    <!-- PrimeVue Dialog: 항목 등록 및 수정 -->
    <Dialog v-model:visible="dialogOpen" class="app-dialog" modal :draggable="false"
        :closable="!busy" :close-on-escape="!busy"
        :header="id !== null ? '항목 수정' : '항목 추가'">

        <form class="dialog-form" @submit.prevent="submit">
            <div class="form-field">
                <label class="form-field__label" for="field-label">항목명</label>
                <input id="field-label" class="native-control" v-model.trim="draft.label"
                    maxlength="50" :disabled="busy" required autofocus @input="dialogMessage = ''"
                    :aria-invalid="dialogMessage && !draft.label.trim() ? true : undefined"
                    :aria-describedby="dialogMessage && !draft.label.trim() ? 'field-error' : undefined">
            </div>

            <div class="form-field">
                <label class="form-field__label" for="field-kind">자료형</label>

                <!-- 기존 항목의 자료형 변경 방지 -->
                <select id="field-kind" class="native-control" v-model="draft.kind"
                    :disabled="busy || id !== null">
                    <option v-for="(label, value) in kinds" :key="value" :value="value">
                        {{ label }}
                    </option>
                </select>
            </div>

            <div v-if="draft.kind === 'choice'" class="form-field">
                <label class="form-field__label" for="field-options">선택지</label>
                <textarea id="field-options" class="native-control" v-model="choices"
                    rows="4" :disabled="busy" required @input="dialogMessage = ''"
                    :aria-invalid="dialogMessage && !choices.trim() ? true : undefined"
                    :aria-describedby="dialogMessage && !choices.trim() ? 'options-help field-error' : 'options-help'"></textarea>
                <p id="options-help" class="form-note">한 줄에 하나씩 입력하세요.</p>
            </div>

            <div class="form-field">
                <label class="form-field__label" for="field-position">표시 순서</label>
                <input id="field-position" class="native-control" v-model.number="draft.position"
                    type="number" min="0" max="9999" step="1" :disabled="busy" required>
            </div>

            <div class="checkbox-row">
                <label class="checkbox-label">
                    <input v-model="draft.required" type="checkbox" :disabled="busy">
                    필수 입력
                </label>
                <label class="checkbox-label">
                    <input v-model="draft.visible" type="checkbox" :disabled="busy">
                    회원 목록에 표시
                </label>
            </div>

            <fieldset class="form-section" :disabled="busy">
                <legend>통계 설정</legend>
                <div class="checkbox-row">
                    <label v-for="key in statisticOptions" :key="key" class="checkbox-label">
                        <input v-model="draft.statistics" type="checkbox" :value="key">
                        {{ statisticLabels[key] }}
                    </label>
                </div>
                <p class="form-note">선택하지 않으면 통계 화면에 표시하지 않습니다.</p>
            </fieldset>

            <AppNotice id="field-error" :message="dialogMessage" severity="error" />

            <div class="dialog-actions">
                <Button v-if="id !== null" class="dialog-destructive" type="button"
                    label="보관" severity="danger" outlined
                    :disabled="busy" @click="openArchive" />

                <Button type="button" label="취소" severity="secondary"
                    :disabled="busy" @click="dialogOpen = false" />

                <Button type="submit" label="저장" :loading="busy" :aria-busy="busy" :disabled="busy" />
            </div>
        </form>
    </Dialog>

    <!-- 항목 보관 확인 -->
    <ConfirmDialog v-if="archiveOpen" title="항목 보관"
        :message="savedLabel + ' 항목을 보관하시겠습니까?'"
        description="기존 회원 입력값은 유지됩니다."
        confirm-text="보관" :busy="busy" :error-message="archiveMessage"
        @cancel="cancelArchive" @confirm="archive" />
</template>
