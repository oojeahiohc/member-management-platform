<script setup>
import { reactive, ref, watch } from 'vue'
import Button from 'primevue/button'
import AppNotice from './AppNotice.vue'
import { regionOptions } from '../utils/regions'

// 1. Props 및 Emit
const props = defineProps({
    member: { type: Object, default: null },
    fields: { type: Array, default: () => [] },
    submitText: { type: String, default: '저장' },
    saving: { type: Boolean, default: false }
})

const emit = defineEmits(['submit', 'cancel'])

// 2. 기본 회원 정보 및 사용자 정의 입력값
const form = reactive({
    name: '',
    age: null,
    gender: '남성',
    region: '대구'
})

const extra = reactive({})
const validationMessage = ref('')
const nameInput = ref(null)

// 3. 기존 회원 정보 복사
watch(
    () => props.member,
    value => {
        for (const key of Object.keys(extra)) {
            delete extra[key]
        }

        for (const field of props.fields) {
            extra[field.id] = value?.extra?.[field.id] ?? ''
        }

        form.name = value?.name ?? ''
        form.age = value?.age ?? null
        form.gender = value?.gender ?? '남성'
        form.region = value?.region ?? '대구'
        validationMessage.value = ''
    },
    { immediate: true }
)

// 4. 회원 입력값 전달
function submitForm() {
    if (props.saving) return

    validationMessage.value = ''

    if (!form.name.trim()) {
        validationMessage.value = '회원 이름을 입력하세요.'
        nameInput.value?.focus()
        return
    }

    const extraValues = {}

    for (const field of props.fields) {
        const value = extra[field.id]

        // 숫자 0과 미입력 값 구분
        if (value !== undefined && value !== null && value !== '') {
            extraValues[field.id] = value
        }
    }

    emit('submit', {
        name: form.name,
        age: form.age,
        gender: form.gender,
        region: form.region,
        extra: extraValues
    })
}
</script>

<template>
    <form class="surface-panel" @submit.prevent="submitForm">
        <!-- CSS: 기본 정보 반응형 Grid -->
        <fieldset class="form-section" :disabled="saving">
            <legend>기본 정보</legend>

            <div class="form-grid">
                <div class="form-field">
                    <label class="form-field__label" for="member-name">회원 이름</label>
                    <input id="member-name" ref="nameInput" class="native-control" v-model.trim="form.name"
                        type="text" maxlength="100" @input="validationMessage = ''"
                        :aria-invalid="validationMessage ? true : undefined"
                        :aria-describedby="validationMessage ? 'name-error' : undefined"
                        placeholder="회원 이름 입력" required>
                    <AppNotice id="name-error" :message="validationMessage" severity="error" />
                </div>
                <div class="form-field">
                    <label class="form-field__label" for="member-age">나이</label>
                    <input id="member-age" class="native-control" v-model.number="form.age" type="number" min="0"
                        :max="Math.max(150, member?.age ?? 0)" step="1" placeholder="현재 나이 입력"
                        aria-describedby="member-age-help" required>
                    <p id="member-age-help" class="form-note">매년 1월 1일에 나이가 1세씩 증가합니다.</p>
                </div>
                <div class="form-field">
                    <label class="form-field__label" for="member-gender">성별</label>
                    <select id="member-gender" class="native-control" v-model="form.gender">
                        <option value="남성">남성</option>
                        <option value="여성">여성</option>
                    </select>
                </div>
                <div class="form-field">
                    <label class="form-field__label" for="member-region">지역</label>
                    <select id="member-region" class="native-control" v-model="form.region">
                        <option v-for="region in regionOptions" :key="region" :value="region">
                            {{ region }}
                        </option>
                    </select>
                </div>
                <div v-if="member" class="form-field">
                    <label class="form-field__label" for="member-registered-date">등록일</label>
                    <input id="member-registered-date" class="native-control" type="text"
                        :value="member.registered_date ?? '-'" disabled>
                </div>
            </div>
        </fieldset>

        <!-- CSS: 사용자 정의 항목 반응형 Grid -->
        <fieldset v-if="fields.length" class="form-section" :disabled="saving">
            <legend>사용자 정의 항목</legend>

            <div class="form-grid">
                <div v-for="field in fields" :key="field.id" class="form-field">
                    <label class="form-field__label" :for="'extra-' + field.id">
                        {{ field.label }}
                    </label>

                    <!-- 선택형 -->
                    <select v-if="field.kind === 'choice'" :id="'extra-' + field.id" class="native-control"
                        v-model="extra[field.id]" :required="field.required">
                        <option value="">선택 안 함</option>
                        <option v-for="option in field.options" :key="option" :value="option">
                            {{ option }}
                        </option>
                    </select>

                    <!-- 정수 및 소수 -->
                    <input v-else-if="['integer', 'decimal'].includes(field.kind)" :id="'extra-' + field.id"
                        class="native-control" v-model.number="extra[field.id]" type="number" min="0"
                        :max="field.kind === 'integer' ? 2147483647 : 1000000000"
                        :step="field.kind === 'integer' ? 1 : 'any'" :placeholder="field.label + ' 입력'"
                        :required="field.required">

                    <!-- 날짜 -->
                    <input v-else-if="field.kind === 'date'" :id="'extra-' + field.id" class="native-control"
                        v-model="extra[field.id]" type="date" :required="field.required">

                    <!-- 문자열 -->
                    <input v-else :id="'extra-' + field.id" class="native-control" v-model.trim="extra[field.id]"
                        type="text" maxlength="255" :placeholder="field.label + ' 입력'" :required="field.required">
                </div>
            </div>
        </fieldset>

        <!-- CSS: 취소 및 저장 Button -->
        <div class="action-row">
            <Button type="button" label="취소" severity="secondary" :disabled="saving" @click="emit('cancel')" />
            <Button type="submit" :label="saving ? '저장 중' : submitText"
                :loading="saving" :aria-busy="saving" :disabled="saving" />
        </div>
    </form>
</template>
