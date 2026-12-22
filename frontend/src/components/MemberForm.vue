<script setup>
import { reactive, watch } from 'vue'

// 1. Props 및 Emit 선언
const props = defineProps({
    member: {
        type: Object,
        default: null   // null이면 등록 상태
    },
    submitText: {
        type: String,
        default: '저장' // 부모에서 전달할 Submit Button 문구
    }
})

// 부모 View에 전달할 submit 이벤트 선언
const emit = defineEmits(['submit'])

// 2. 반응형 상태 선언
// Props를 직접 변경하지 않도록 별도의 입력 상태 관리
const form = reactive({
    name: '',
    age: null,
    gender: '남성',
    region: '대구'
})

// 3. Props 변경 감지
watch(
    () => props.member,
    (value) => {
        // 기존 회원 정보가 있으면 복사하고 없으면 기본값 설정
        form.name = value?.name ?? ''
        form.age = value?.age ?? null
        form.gender = value?.gender ?? '남성'
        form.region = value?.region ?? '대구'
    },
    { immediate: true }
)

// 4. Form 제출 처리
function submitForm() {
    // 공백만 입력한 경우 등록 및 수정 방지
    if (form.name === '') {
        alert('회원 이름을 입력하세요.')
        return
    }

    // Form 입력값을 복사한 객체를 부모 View에 전달
    emit('submit', {
        name: form.name,
        age: form.age,
        gender: form.gender,
        region: form.region
    })
}
</script>
<!-- 5. 회원 입력 Form Template -->
<template>
    <!-- 기본 Submit 동작 방지 및 submitForm() 실행 -->
    <form @submit.prevent="submitForm">
        <fieldset>
            <legend>회원 정보</legend>
            <p>
                <label for="member-name">회원 이름</label>
                <input id="member-name" v-model.trim="form.name" type="text" required>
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
        <!-- 부모에게 전달받은 Button 문구 출력 -->
        <button type="submit">{{ submitText }}</button>
    </form>
</template>