import axios from 'axios';

// 환경 변수에 설정된 Server 주소로 공통 Axios 인스턴스 생성
const http = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL
})

export default http;