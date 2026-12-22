<script setup>
import { reactive, watch } from 'vue'

// 1. Custom Directive 선언

// Directive가 적용된 입력 요소가 DOM에 연결되면 포커스 이동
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
    submitText: {
        type: String,
        default: '저장'
    }
})

const emit = defineEmits(['submit'])

// 3. 반응형 상태 선언
const form = reactive({
    name: '',
    age: null,
    gender: '남성',
    region: '대구'
})

// 4. Props 변경 감지 및 Form에 값 복사
watch(
    () => props.member,
    (value) => {
        form.name = value?.name ?? ''
        form.age = value?.age ?? null
        form.gender = value?.gender ?? '남성'
        form.region = value?.region ?? '대구'
    },
    { immediate: true }
)

// 5. Form 입력값 전달
function submitForm() {
    if (form.name === '') {
        alert('회원 이름을 입력하세요.')
        return
    }

    emit('submit', {
        name: form.name,
        age: form.age,
        gender: form.gender,
        region: form.region
    })
}
</script>
<!-- 6. 회원 입력 Form Template -->
<template>
    <form @submit.prevent="submitForm">
        <fieldset>
            <legend>회원 정보</legend>
            <!-- v-focus를 적용하여 자동으로 포커스 이동 -->
            <p>
                <label for="member-name">회원 이름</label>
                <input id="member-name" v-focus v-model.trim="form.name" type="text" required>
            </p>
            <p>
                <label for="member-age">나이</label>
                <input id="member-age" v-model.number="form.age" type="number" required>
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
        </fieldset>
        <button type="submit">{{ submitText }}</button>
    </form>
</template>