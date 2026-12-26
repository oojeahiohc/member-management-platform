import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import http from '../api/http'


export const useWorkspace = defineStore('workspace', () => {

    // 1. 조직 상태
    const profile = ref(null)
    const fields = ref([])


    // 2. 조직 관리자 권한
    const owner = computed(() => {
        return profile.value?.role === 'owner'
    })


    // 3. 현재 조직 정보 및 사용자 정의 항목 조회
    async function refresh() {
        const [me, list] = await Promise.all([
            http.get('/me'),
            http.get('/fields')
        ])

        profile.value = me.data
        fields.value = list.data
    }


    // 4. 조직 상태 초기화
    function clear() {
        profile.value = null
        fields.value = []
    }


    return {
        profile,
        fields,
        owner,
        refresh,
        clear
    }
})