<script setup>
import { reactive, ref } from 'vue'

const statusMessage = ref('회원 정보를 입력하세요.')

const member = reactive({
  name: '',
  age: null,
  gender: '남성',
  region: '대구'
})

function submitMember() {
  statusMessage.value = `${member.name} 회원 정보를 확인했습니다.`
}

function resetForm() {
  member.name = ''
  member.age = null
  member.gender = '남성'
  member.region = '대구'

  statusMessage.value = '회원 정보를 입력하세요.'
}

</script>

<template>
  <header>
    <h1>회원 관리 프로그램</h1>
  </header>
  <main>
    <section aria-labelledby="member-form-title">
      <h2 id="member-form-title">회원 등록</h2>

      <form @submit.prevent="submitMember">
        <fieldset>
          <legend>회원 정보</legend>
          <p>
            <label for="member-name">회원 이름</label>
            <input id="member-name" v-model.trim="member.name" type="text" required>
          </p>
          <p>
            <label for="member-age">나이</label>
            <input id="member-age" v-model.number="member.age" type="number" required>
          </p>
          <p>
            <label for="member-gender">성별</label>
            <select id="member-gender" v-model="member.gender">
              <option value="남성">남성</option>
              <option value="여성">여성</option>
            </select>
          </p>
          <p>
            <label for="member-region">지역</label>
            <select id="member-region" v-model="member.region">
              <option value="서울">서울</option>
              <option value="대구">대구</option>
              <option value="대전">대전</option>
            </select>
          </p>
        </fieldset>
        <button type="submit" :disabled="member.name === '' || member.age === null || member.age === ''">
          입력 확인
        </button>
        <button type="button" @click="resetForm">초기화</button>
      </form>
      <p>{{ statusMessage }}</p>
    </section>
    <section aria-labelledby="member-preview-title">
      <h2 id="member-preview-title">입력 내용</h2>
      <dl>
        <dt>회원 이름</dt>
        <dd>{{ member.name }}</dd>

        <dt>나이</dt>
        <dd>{{ member.age }}</dd>

        <dt>성별</dt>
        <dd>{{ member.gender }}</dd>

        <dt>지역</dt>
        <dd>{{ member.region }}</dd>
      </dl>
    </section>
  </main>
  <footer>
    <small>&copy; 2026 CHJ. All rights reserved.</small>
  </footer>
</template>

<style scoped></style>