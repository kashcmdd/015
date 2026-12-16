<script lang="ts" setup>
import { Toaster } from '@/components/ui/sonner'
const { locale } = useI18n()
await useSeo({ locale: locale.value })
const appConfig = useMyAppConfig()
const bgUrl = computed(() => appConfig.value?.site_bg_url)
const enableBg = computed(() => appConfig.value?.site_enable_bg ?? true)
</script>
<template>
    <div class="h-dvh w-screen">
        <GlobalDrawer />
        <GlobalDayjs />
        <Toaster position="top-center" richColors closeButton />
        <div v-if="enableBg && bgUrl" class="fixed inset-0 z-[-1] overflow-hidden bg-background">
            <img class="size-full object-cover opacity-15" :src="bgUrl" />
        </div>
        <div class="size-full flex flex-col items-center overflow-y-auto p-5 lg:p-10">
            <Navbar />
            <slot />
        </div>
    </div>
</template>
