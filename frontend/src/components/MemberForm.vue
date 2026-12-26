<script setup>
import { reactive, watch } from 'vue'

// 1. 자동 Focus Directive
const vFocus = {
    mounted(element) {
        element.focus()
    }
}

// 2. Props 및 Emit 선언
const props = defineProps({
    member: {
        type: Object,
        default: null
    },

    fields: {
        type: Array,
        default: () => []
    },

    submitText: {
        type: String,
        default: '저장'
    },

    saving: {
        type: Boolean,
        default: false
    }
})

const emit = defineEmits(['submit'])

// 3. 기본 회원 입력값
const form = reactive({
    name: '',
    age: null,
    gender: '남성',
    region: '대구'
})

// 4. 사용자 정의 항목 입력값
const extra = reactive({})

// 5. 수정 대상 회원의 기존 데이터 복사
watch(
    () => props.member,
    (value) => {

        // 기존 extra의 Key 제거
        for (const key of Object.keys(extra)) {
            delete extra[key]
        }

        // 사용 중인 항목의 기존 입력값만 복사
        for (const field of props.fields) {
            extra[field.id] = value?.extra?.[field.id] ?? ''
        }

        form.name = value?.name ?? ''
        form.age = value?.age ?? null
        form.gender = value?.gender ?? '남성'
        form.region = value?.region ?? '대구'

    },
    { immediate: true }
)

// 6. 입력값 제출
function submitForm() {
    if (props.saving) return

    if (!form.name.trim()) {
        alert('회원 이름을 입력하세요.')
        return
    }

    // 현재 사용하는 항목의 입력값만 전달
    const extraValues = {}

    for (const field of props.fields) {
        const value = extra[field.id]

        // 미입력과 숫자 0을 구분
        if (value !== undefined && value !== null && value !== '') {
            extraValues[field.id] = value
        }
    }

    // 기본 정보와 사용자 정의 입력값을 부모 View에 전달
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
    <form @submit.prevent="submitForm">
        <fieldset :disabled="saving">
            <legend>회원 정보</legend>
            <!-- 7. 기본 회원 입력 요소 -->
            <p>
                <label for="member-name">회원 이름</label>
                <input id="member-name" v-focus v-model.trim="form.name" type="text" maxlength="100" required>
            </p>
            <p>
                <label for="member-age">나이</label>
                <input id="member-age" v-model.number="form.age" type="number" min="0" max="150" step="1" required>
            </p>
            <p>
                <label for="member-gender">성별</label>
                <select id="member-gender" v-model="form.gender">
                    <option value="남성">남성</option>
                    <option value="여성">여성</option>
                </select>
            </p>
            <p>
                <label for="member-region">지역</label>
                <select id="member-region" v-model="form.region">
                    <option value="서울">서울</option>
                    <option value="대구">대구</option>
                    <option value="대전">대전</option>
                </select>
            </p>
            <!-- 8. 조직별 사용자 정의 입력 요소 -->
            <p v-for="field in fields" :key="field.id">
                <label :for="'extra-' + field.id">
                    {{ field.label }}{{ field.required ? ' *' : '' }}
                </label>
                <!-- 선택형 -->
                <select v-if="field.kind === 'choice'" :id="'extra-' + field.id" v-model="extra[field.id]"
                    :required="field.required">
                    <option value="">선택 안 함</option>
                    <option v-for="option in field.options" :key="option" :value="option">
                        {{ option }}
                    </option>
                </select>
                <!-- 정수 및 소수 -->
                <input v-else-if="['integer', 'decimal'].includes(field.kind)" :id="'extra-' + field.id"
                    v-model.number="extra[field.id]" type="number" min="0"
                    :max="field.kind === 'integer' ? 2147483647 : 1000000000"
                    :step="field.kind === 'integer' ? 1 : 'any'" :required="field.required">
                <!-- 날짜 -->
                <input v-else-if="field.kind === 'date'" :id="'extra-' + field.id" v-model="extra[field.id]" type="date"
                    :required="field.required">
                <!-- 문자열 -->
                <input v-else :id="'extra-' + field.id" v-model.trim="extra[field.id]" type="text" maxlength="255"
                    :required="field.required">
            </p>
            <button type="submit">
                {{ saving ? '저장 중...' : submitText }}
            </button>
        </fieldset>
    </form>
</template>