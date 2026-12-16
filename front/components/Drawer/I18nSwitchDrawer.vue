<script setup lang="ts">
import { cx } from 'class-variance-authority'
import type { Locale } from '@intlify/core-base'

const props = defineProps<{
    hide: () => void
}>()

const { locales, setLocale, locale: currentLocale, t } = useI18n()

const switchLocale = async (locale: Locale) => {
    await setLocale(locale)
    props.hide()
}
</script>

<template>
    <div class="flex flex-col gap-1 py-2">
        <div class="font-display text-2xl font-normal tracking-wide mb-3">{{ t('i18n.switchLocale') }}</div>
        <div
            v-for="locale in locales"
            :key="locale.code"
            :class="cx('rounded-md hover:bg-accent p-2 cursor-pointer', currentLocale === locale.code && 'bg-accent font-bold')"
            @click="() => switchLocale(locale.code)"
        >
            {{ locale.name }}
        </div>
    </div>
</template>
