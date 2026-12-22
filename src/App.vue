<template>
  <header>
    <h1>회원 관리 프로그램</h1>
    <!-- RouterLink로 메뉴와 URL 연결 -->
    <nav aria-label="주요 메뉴">
      <ul>
        <li>
          <RouterLink to="/members">회원 목록</RouterLink>
        </li>
        <li>
          <RouterLink to="/members/new">회원 등록</RouterLink>
        </li>
      </ul>
    </nav>
  </header>
  <!-- 현재 Route에 연결된 View 출력 -->
  <main>
    <RouterView />
  </main>
  <footer>
    <small>&copy; 2026 CHJ. All rights reserved.</small>
  </footer>
</template>
<style scoped></style>