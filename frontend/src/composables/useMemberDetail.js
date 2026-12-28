import { onMounted, ref } from 'vue'
import { getMember } from '../api/memberApi'

export function useMemberDetail(memberId) {
    const member = ref(null)
    const loading = ref(true)
    const notFound = ref(false)
    const errorMessage = ref('')

    onMounted(async () => {
        try {
            const response = await getMember(memberId)
            member.value = response.data
        } catch (error) {
            if (error.response?.status === 404) {
                notFound.value = true
            } else {
                errorMessage.value = '회원 정보를 불러오지 못했습니다.'
            }
        } finally {
            loading.value = false
        }
    })

    return { member, loading, notFound, errorMessage }
}
