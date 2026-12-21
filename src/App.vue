<script setup>
import { computed, reactive, ref, watch } from 'vue'

// 1. 반응형 상태 선언

// 전체 회원 Array
const members = ref([
  { id: 1, name: '홍길동', age: 28, gender: '남성', region: '대구' },
  { id: 2, name: '김철수', age: 31, gender: '남성', region: '대전' }
])

const nextId = ref(3)       // 새 회원에게 부여할 번호
const editingId = ref(null) // 수정 중인 회원 번호(null이면 등록 상태)
const keyword = ref('')     // 이름 검색어
const statusMessage = ref('회원 정보를 입력하세요.') // 안내 메시지

// 회원 등록 및 수정 Form의 입력 상태
const member = reactive({
  name: '',
  age: null,
  gender: '남성',
  region: '대구'
})

// 2. 계산된 상태 및 변경 감지

// 전체 회원 수 계산
const memberCount = computed(() => members.value.length)

// 원본 Array를 변경하지 않고 검색 결과 계산
const filteredMembers = computed(() => {
  const value = keyword.value.trim()

  // 검색어가 없으면 전체 회원 반환
  if (value === '') return members.value

  // 이름에 검색어가 포함된 회원만 반환
  return members.value.filter(member => member.name.includes(value))
})

// 검색어 변경 감지 및 변경 전후 값 출력
watch(keyword, (newValue, oldValue) => {
  console.log(`검색어 변경: ${oldValue} => ${newValue}`)
})

// 3. CRUD 및 Form 처리

// Form 입력값  초기화 및 등록 상태 전환
function resetForm() {
  member.name = ''
  member.age = null
  member.gender = '남성'
  member.region = '대구'
  editingId.value = null
}

// 회원 수정 취소 및 안내 메시지 초기화
function cancelEdit() {
  resetForm()
  statusMessage.value = '회원 정보를 입력하세요.'
}

// 회원 등록
function createMember() {
  // 입력값을 새로운 회원 객체로 생성하여 Array에 추가
  members.value.push({
    id: nextId.value,
    name: member.name,
    age: member.age,
    gender: member.gender,
    region: member.region
  })

  // 다음 회원에게 부여할 번호 증가
  nextId.value += 1
  statusMessage.value = '회원이 등록되었습니다.'

  resetForm()
}

// 회원 수정 시작
function startEdit(target) {
  // 수정할 회원 번호 저장
  editingId.value = target.id

  // 수정 완료 전까지 원본 데이터가 변경되지 않도록 Form에 복사
  member.name = target.name
  member.age = target.age
  member.gender = target.gender
  member.region = target.region

  statusMessage.value = `${target.name} 회원 정보를 수정합니다.`

}

// 회원 수정
function updateMember() {
  // 수정 중인 회원 번호와 일치하는 회원 객체 검색
  const target = members.value.find(member => member.id === editingId.value)

  // 해당 회원이 존재하지 않으면 함수 종료
  if (!target) return

  // 기존 회원 객체의 Property를 Form 입력값으로 변경
  target.name = member.name
  target.age = member.age
  target.gender = member.gender
  target.region = member.region

  statusMessage.value = '회원 정보가 수정되었습니다.'

  resetForm()
}

// Form 제출 및 회원 등록, 수정 구분
function submitMember() {
  // 이름과 나이 입력 여부 확인
  if (member.name === '' || member.age === null || member.age === '') {
    statusMessage.value = '회원 이름과 나이를 입력하세요.'
    return
  }

  // 수정 중인 회원 번호가 없으면 등록
  if (editingId.value === null) {
    createMember()
    return
  }

  // 수정 중인 회원 번호가 있으면 수정
  updateMember()
}

// 회원 삭제
function removeMember(id) {
  // 삭제 확인창에서 취소하면 함수 종료
  if (!confirm('삭제하시겠습니까?')) return

  // 삭제할 회원을 제외한 새로운 Array로 교체
  members.value = members.value.filter(member => member.id !== id)

  // 현재 수정 중인 회원을 삭제하면 Form 초기화
  if (editingId.value === id) {
    resetForm()
  }

  statusMessage.value = '회원이 삭제되었습니다.'
}
</script>

<!-- 4. Template 작성 -->
<template>
  <header>
    <h1>회원 관리 프로그램</h1>
  </header>
  <main>
    <!-- 회원 등록 및 수정 Form -->
    <section aria-labelledby="member-form-title">

      <!-- editingId에 따라 Form 제목 변경 -->
      <h2 id="member-form-title">
        {{ editingId === null ? '회원 등록' : '회원 수정' }}
      </h2>

      <!-- 기본 Submit 동작 방지 및 submitMember() 실행 -->
      <form @submit.prevent="submitMember">
        <fieldset>
          <legend>회원 정보</legend>

          <!-- 회원 이름과 상태 연결 및 앞뒤 공백 제거 -->
          <p>
            <label for="member-name">회원 이름</label>
            <input id="member-name" v-model.trim="member.name" type="text" required>
          </p>

          <!-- 나이와 상태 연결 및 숫자 타입 변환 -->
          <p>
            <label for="member-age">나이</label>
            <input id="member-age" v-model.number="member.age" type="number" required>
          </p>

          <!-- 성별 선택값과 상태 연결 -->
          <p>
            <label for="member-gender">성별</label>
            <select id="member-gender" v-model="member.gender">
              <option value="남성">남성</option>
              <option value="여성">여성</option>
            </select>
          </p>

          <!-- 지역 선택값과 상태 연결 -->
          <p>
            <label for="member-region">지역</label>
            <select id="member-region" v-model="member.region">
              <option value="서울">서울</option>
              <option value="대구">대구</option>
              <option value="대전">대전</option>
            </select>
          </p>
        </fieldset>

        <!-- 이름과 나이 입력 여부에 따라 Button 비활성화 및 등록, 수정 문구 변경 -->
        <button type="submit" :disabled="member.name === '' || member.age === null || member.age === ''">
          {{ editingId === null ? '등록' : '수정' }}
        </button>

        <!-- 수정 상태에서만 수정 취소 Button 표시 -->
        <button v-if="editingId !== null" type="button" @click="cancelEdit">수정 취소</button>
      </form>

      <!-- 상태 안내 메시지 출력 -->
      <p>{{ statusMessage }}</p>
    </section>

    <!-- 회원 목록 및 이름 검색 -->
    <section aria-labelledby="member-list-title">
      <h2 id="member-list-title">회원 목록</h2>

      <!-- 전체 회원 수 출력 -->
      <p>전체 회원: {{ memberCount }}명</p>

      <!-- 검색 Input과 keyword 상태 연결 -->
      <p>
        <label for="member-search">이름 검색</label>
        <input id="member-search" v-model="keyword" type="search">
      </p>

      <!-- 회원 목록 상태에 따른 조건부 렌더링 -->
      <p v-if="members.length === 0">등록된 회원이 없습니다.</p>
      <p v-else-if="filteredMembers.length === 0">검색 결과가 없습니다.</p>

      <!-- 검색 결과가 존재하면 회원 목록 렌더링 -->
      <table v-else>
        <caption>회원 목록</caption>

        <thead>
          <tr>
            <th scope="col">번호</th>
            <th scope="col">회원 이름</th>
            <th scope="col">나이</th>
            <th scope="col">성별</th>
            <th scope="col">지역</th>
            <th scope="col">관리</th>
          </tr>
        </thead>
        <tbody>
          <!-- 검색 결과 반복 렌더링 및 회원 번호를 고유 식별자로 지정 -->
          <tr v-for="member in filteredMembers" :key="member.id">
            <td>{{ member.id }}</td>
            <td>{{ member.name }}</td>
            <td>{{ member.age }}</td>
            <td>{{ member.gender }}</td>
            <td>{{ member.region }}</td>
            <td>
              <!-- 수정 함수에 선택한 회원 객체 전달 -->
              <button type="button" @click="startEdit(member)">수정</button>

              <!-- 삭제 함수에 선택한 회원 번호 전달 -->
              <button type="button" @click="removeMember(member.id)">삭제</button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>
  </main>
  <footer>
    <small>&copy; 2026 CHJ. All rights reserved.</small>
  </footer>
</template>

<style scoped></style>