<script setup>
import { onMounted, reactive, ref, watch } from 'vue'

// 1. Props 및 Emit 선언

const props = defineProps({
    member: {
        type: Object, // 수정할 회원 객체
        default: null // null이면 등록 상태
    }
})

// 부모에게 전달할 등록, 수정 및 수정 취소 이벤트
const emit = defineEmits(['submit', 'cancel'])

// 2. 반응형 상태 및 Form 초기화

// 회원 이름 입력 요소를 참조할 Template Ref
const nameInput = ref(null)

// Props를 직접 변경하지 않도록 별도의 입력 상태 관리
const form = reactive({
    name: '',
    age: null,
    gender: '남성',
    region: '대구'
})

// Form 입력값 초기화
function resetForm() {
    form.name = ''
    form.age = null
    form.gender = '남성'
    form.region = '대구'
}

// 3. Props 변경 감지 및 Lifecycle 처리

watch(
    // 전달받은 회원 객체의 변경 감지
    () => props.member,
    (value) => {
        // 회원 객체가 있으면 정보를 복사하고 없으면 기본값 설정
        // ?. : null 또는 undefined가 아닐 때 Property 접근
        // ?? : null 또는 undefined이면 기본값 사용
        form.name = value?.name ?? ''
        form.age = value?.age ?? null
        form.gender = value?.gender ?? '남성'
        form.region = value?.region ?? '대구'
    },
    { immediate: true } // watch 등록 시 콜백 함수 즉시 실행
)

// Component가 DOM에 마운트된 후 회원 이름 입력창으로 포커스 이동
onMounted(() => {
    nameInput.value?.focus()
})

// 4. 회원 등록 및 수정 요청

function submitForm() {
    // 공백만 입력한 경우 등록 및 수정 방지
    if (form.name === '') {
        alert('회원 이름을 입력하세요.')
        nameInput.value?.focus()
        return
    }

    // 부모에게 submit 이벤트와 Form 입력값을 복사한 객체 전달
    emit('submit', {
        name: form.name,
        age: form.age,
        gender: form.gender,
        region: form.region
    })

    // 신규 회원 등록 후 Form 초기화
    if (props.member === null) {
        resetForm()
    }
}
</script>
<!-- 5. 회원 입력 Form Template -->
<template>
    <!-- 기본 Submit 동작 방지 및 submitForm() 실행 -->
    <form @submit.prevent="submitForm">
        <fieldset>
            <!-- 회원 객체 존재 여부에 따라 등록, 수정 제목 변경 -->
            <legend>{{ member ? '회원 수정' : '회원 등록' }}</legend>
            <p>
                <label for="member-name">회원 이름</label>
                <!-- 입력 요소와 Template Ref 연결 -->
                <input id="member-name" ref="nameInput" v-model.trim="form.name" type="text" required>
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
        <!-- 입력 여부에 따라 Button 비활성화 및 등록, 수정 문구 변경 -->
        <button type="submit" :disabled="form.name === '' || form.age === null || form.age === ''">
            {{ member ? '수정' : '등록' }}
        </button>
        <!-- 수정 상태에서만 표시하고 부모에게 수정 취소 이벤트 전달 -->
        <button v-if="member" type="button" @click="emit('cancel')">수정 취소</button>
    </form>
</template>