import axios from 'axios';

// 공통 설정이 적용된 Axios 인스턴스 생성
const http = axios.create({
    // 환경 변수에셔 Backend Server 주소 가져오기
    baseURL: import.meta.env.VITE_API_BASE_URL
})

export default http;