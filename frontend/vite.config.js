import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
    plugins: [
        vue()
    ],

    resolve: {
        alias: {
            '@': fileURLToPath(new URL('./src', import.meta.url))
        }
    },

    server: {
        host: 'localhost',  // 개발 Server 접속 Host
        port: 5173,         // 개발 Server Port
        strictPort: true,   // 지정한 Port 사용 불가 시 실행 중단

        // /api 요청을 FastAPI로 전달
        proxy: {
            '/api/': {
                target: 'http://127.0.0.1:8000', // Backend 주소
                rewrite: path => path.replace(/^\/api/, '') // /api 접두사 제거
            }
        }
    }
})