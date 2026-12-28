import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { errorText } from '../utils/apiError'

export function useMemberSave(save, destination) {
    const router = useRouter()
    const saving = ref(false)
    const errorMessage = ref('')
    const conflict = ref(false)

    async function saveMember(form) {
        if (saving.value) return

        saving.value = true
        errorMessage.value = ''
        conflict.value = false

        let saved = false
        const navigationError = '회원 정보가 저장되었지만 화면을 이동하지 못했습니다. 회원 목록을 확인하세요.'

        try {
            await save(form)
            saved = true

            // 이동 중에도 기존 Form이 표시되므로 중복 제출을 계속 차단
            const failure = await router.push(destination)
            if (failure) errorMessage.value = navigationError
        } catch (error) {
            conflict.value = !saved && error.response?.status === 409
            errorMessage.value = saved
                ? navigationError
                : errorText(error, '입력한 회원 정보를 확인하세요.')
        } finally {
            saving.value = false
        }
    }

    return { saving, errorMessage, conflict, saveMember }
}
