export function errorText(error, fallback) {
    const detail = error.response?.data?.detail
    return typeof detail === 'string' ? detail : fallback
}
