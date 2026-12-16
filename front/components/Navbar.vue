<template>
    <header class="sticky top-0 z-20 mb-4 flex w-full flex-row items-center justify-between gap-3 lg:w-200">
        <div class="flex min-w-0 cursor-pointer select-none items-center gap-3" @click="router.push('/about')">
            <span class="grid size-10 shrink-0 place-items-center border border-input bg-card" aria-hidden="true">
                <img class="size-7" src="/logo.svg" alt="" />
            </span>
            <span class="flex min-w-0 flex-col leading-none">
                <span class="truncate font-display text-[26px] font-normal tracking-wide">{{ siteTitle }}</span>
                <span class="mt-1 font-mono text-[9px] uppercase tracking-[0.18em] text-muted-foreground">homelab share</span>
            </span>
        </div>
        <nav class="flex flex-row items-center gap-1 rounded-md border border-border bg-card/90 p-1.5">
            <div
                v-for="item in routes"
                :key="item.key"
                :class="
                    cx(
                        'relative flex cursor-pointer select-none flex-row items-center gap-2 rounded-sm px-3 py-2 text-xs font-medium tracking-wide transition-colors',
                        isActive(item) ? 'text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground',
                        item?.className
                    )
                "
                @click="handleClick(item)"
            >
                <motion.div
                    v-if="isActive(item)"
                    layoutId="navbar-active"
                    class="absolute inset-0 size-full rounded-sm border border-primary/30 bg-primary/10"
                />
                <component :is="item.icon" v-if="item.icon" class="relative size-4" />
                <span v-if="item.name" class="relative hidden sm:block">{{ item.name }}</span>
            </div>
        </nav>
    </header>
</template>

<script setup lang="ts">
import { cx } from 'class-variance-authority'
import { motion } from 'motion-v'
import { LucideGlobe, LucideClipboardType, LucidePaperclip } from '@lucide/vue'
import showDrawer from '@/lib/showDrawer'
import I18nSwitchDrawer from './Drawer/I18nSwitchDrawer.vue'
import renderI18n from '@/lib/renderI18n'
const { t, locale } = useI18n()
const appConfig = useMyAppConfig()
const siteTitle = computed(() => renderI18n(appConfig.value?.site_title ?? {}, 'en', locale.value))
const routes = computed(() => [
    { name: t('navbar.file'), key: 'file', icon: LucidePaperclip },
    { name: t('navbar.text'), key: 'text', icon: LucideClipboardType },
    {
        key: 'i18n',
        icon: LucideGlobe,
        onClick: () => {
            showDrawer({
                render: (props) => h(I18nSwitchDrawer, { ...props }),
            })
        },
        className: 'justify-center',
    },
])
const route = useRoute()
const router = useRouter()
const type = computed(() => route?.query?.type)

const isActive = (item: { key: string; isActive?: (item: { key: string }) => boolean }) => {
    const { key, isActive } = item || {}
    return isActive ? isActive(item) : type.value === key
}

const handleClick = (item: { key: string; onClick?: () => void }) => {
    const { key, onClick } = item || {}
    if (onClick) {
        onClick()
        return
    }
    router.push({
        path: '/',
        query: {
            ...route.query,
            type: key,
        },
    })
}
</script>
