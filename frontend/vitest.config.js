import { defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'

// 1. 테스트 환경 설정
export default defineConfig({
    plugins: [vue()], // 테스트 환경에서 .vue 파일 처리

    test: {
        environment: 'jsdom',   // 테스트용 DOM 환경
        restoreMocks: true      // 각 테스트 실행 전 변경한 Spy 복구
    }
})
