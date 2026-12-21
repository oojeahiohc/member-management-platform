<script setup>
import { computed, ref } from 'vue'

// 1. 자식 Component 불러오기

import MemberForm from './components/MemberForm.vue'
import MemberTable from './components/MemberTable.vue'

// 2. 반응형 상태 선언

// 전체 회원 Array
const members = ref([
  { id: 1, name: '홍길동', age: 28, gender: '남성', region: '대구' },
  { id: 2, name: '김철수', age: 31, gender: '남성', region: '대전' }
])

const nextId = ref(3)           // 새 회원에게 부여할 번호
const editingMember = ref(null) // 수정 중인 회원 객체(null이면 등록 상태)
const keyword = ref('')         // 이름 검색어

// 3. 계산된 상태

// 전체 회원 수 계산
const memberCount = computed(() => members.value.length)

// 자식 Component에 전달할 검색 결과 계산
const filteredMembers = computed(() => {
  const value = keyword.value.trim()

  // 검색어가 없으면 전체 회원 반환
  if (value === '') {
    return members.value
  }

  // 이름에 검색어가 포함된 회원만 반환
  return members.value.filter(member => member.name.includes(value))
})

// 4. CRUD 처리

// MemberForm의 submit 이벤트로 전달받은 회원 정보 저장
function saveMember(form) {
  if (editingMember.value === null) {
    // 회원 등록
    members.value.push({
      id: nextId.value++, // 현재 번호를 사용한 후 1 증가
      ...form             // Spread Syntax로 form의 Property 복사
    })
  } else {
    // 회원 수정: 기존 회원 객체에 form의 Property 복사
    Object.assign(editingMember.value, form)
  }

  // 등록 상태로 전환하고 자식 Component의 Form 초기화 유도
  editingMember.value = null
}

// MemberTable의 edit 이벤트로 전달받은 회원 객체 저장
// 변경된 객체는 MemberForm의 Prop으로 전달되어 watch()에 의해 Form에 반영된다.
function startEdit(member) {
  editingMember.value = member
}

// MemberTable의 delete 이벤트로 전달받은 회원 번호로 삭제
function removeMember(id) {
  // 삭제 여부 확인
  if (!confirm('삭제하시겠습니까?')) {
    return
  }

  // 삭제할 회원을 제외한 새로운 Array로 교체
  members.value = members.value.filter(member => member.id !== id)

  // 현재 수정 중인 회원을 삭제하면 등록 상태로 전환
  if (editingMember.value?.id === id) {
    editingMember.value = null
  }
}
</script>

<!-- 5. Component 연결 및 Template 작성 -->
<template>
  <header>
    <h1>회원 관리 프로그램</h1>
  </header>
  <main>
    <!-- 회원 등록 및 수정 영역 -->
    <section aria-labelledby="member-form-title">
      <h2 id="member-form-title">회원 정보</h2>

      <!--
      :member → 수정할 회원 객체 전달
      @submit → 등록 및 수정 요청 처리
      @cancel → 수정 취소 및 등록 상태 전환
      -->
      <MemberForm :member="editingMember" @submit="saveMember" @cancel="editingMember = null" />
    </section>

    <!-- 회원 목록 및 검색 영역 -->
    <section aria-labelledby="member-list-title">
      <h2 id="member-list-title">회원 목록</h2>

      <!-- 전체 회원 수 출력 -->
      <p>전체 회원: {{ memberCount }}명</p>

      <!-- 검색어와 keyword 상태 연결 -->
      <p>
        <label for="member-search">이름 검색</label>
        <input id="member-search" v-model="keyword" type="search">
      </p>

      <!-- 등록된 회원이 없으면 안내 메시지 출력 -->
      <p v-if="members.length === 0">등록된 회원이 없습니다.</p>

      <!--
      :members → 검색 결과 전달
      @edit → 회원 수정 시작 요청 처리
      @delete → 회원 삭제 요청 처리
      -->
      <MemberTable v-else :members="filteredMembers" @edit="startEdit" @delete="removeMember" />
    </section>
  </main>
  <footer>
    <small>&copy; 2026 CHJ. All rights reserved.</small>
  </footer>
</template>

<style scoped></style>