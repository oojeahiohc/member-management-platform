<script setup>
import { useRouter } from 'vue-router'
import Button from 'primevue/button'
import AppNotice from '../components/AppNotice.vue'

const router = useRouter()
</script>

<template>
    <section class="page-layout" aria-labelledby="not-found-title">
        <h1 id="not-found-title" class="page-title">페이지를 찾을 수 없습니다.</h1>

        <div class="surface-panel">
            <AppNotice message="요청한 페이지가 존재하지 않습니다. 주소를 확인하세요." severity="warning" />

            <div class="action-row">
                <Button type="button" label="내 조직으로 이동" @click="router.push('/spaces')" />
            </div>
        </div>
    </section>
</template>
