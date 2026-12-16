<script setup lang="ts">
import { useQuery } from '@tanstack/vue-query'
import { Skeleton } from '@/components/ui/skeleton'
import getFileSize from '~/lib/getFileSize'
import useMyAppConfig from '@/composables/useMyAppConfig'
import { useFeatureMeta } from '@/composables/useFeatureMeta'
import Progress from '~/components/ui/progress/Progress.vue'
import renderI18n from '~/lib/renderI18n'
import { I18nT } from 'vue-i18n'
import { calcNativeHash } from '~/lib/calcFileHash'
import { Avatar, AvatarImage, AvatarFallback } from '@/components/ui/avatar'
import { Accordion, AccordionItem, AccordionTrigger, AccordionContent } from '@/components/ui/accordion'
import MarkdownRender from '@/components/MarkdownRender.vue'

const { locale } = useI18n()
const appConfig = useMyAppConfig()
const featureMeta = useFeatureMeta()
const { data, isLoading } = useQuery({
    queryKey: ['about'],
    queryFn: async () => {
        const data = await $fetch<{
            data: {
                file: {
                    maximun: number
                    current: number
                }
                bg_url?: string
                avatar?: string
                name?: string
                email?: string
                url?: string
                content?: Record<string, string>
            }
        }>('/api/about')
        return data?.data
    },
})
const { t } = useI18n()

const { state: userAvatar } = useAsyncState(async () => {
    if (!data?.value?.email) return null
    const buffer = new TextEncoder().encode(data.value.email.trim().toLowerCase())
    const hash = await calcNativeHash(buffer, 'SHA-256')
    return `https://www.gravatar.com/avatar/${hash}?d=retro`
}, null)
</script>

<template>
    <template v-if="isLoading">
        <div class="flex flex-col gap-2">
            <Skeleton class="aspect-[3/1] w-full rounded-lg" />
            <div class="flex flex-col gap-2 items-center">
                <Skeleton class="h-6 w-32 rounded" />
                <Skeleton class="h-4 w-52 rounded" />
            </div>
        </div>
    </template>
    <template v-else>
        <NuxtImg v-if="data?.bg_url" :src="data?.bg_url" class="aspect-[3/1] w-full rounded-lg object-cover" />
        <div class="flex flex-col gap-2 items-center">
            <img src="/logo.svg" alt="" class="mx-auto size-14" aria-hidden="true" />
            <div class="font-display text-3xl tracking-wide">{{ renderI18n(appConfig?.site_title ?? {}, 'en', locale) }}</div>
            <div class="text-sm opacity-75 text-center px-5">
                <I18nT keypath="page.about.powerBy" tag="span">
                    <NuxtLink href="https://github.com/keven1024/015" target="_blank" class="text-primary hover:underline">015</NuxtLink>
                </I18nT>
            </div>
        </div>
    </template>

    <div class="font-mono text-[10px] uppercase tracking-[0.16em] text-muted-foreground">{{ t('page.about.systemInfo') }}</div>
    <template v-if="isLoading">
        <div class="flex flex-row gap-2">
            <Skeleton class="w-full h-20 rounded-lg" v-for="i in 2" :key="i" />
        </div>
    </template>
    <template v-else>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
            <div class="rounded-md bg-card/60 border border-border flex-1 flex flex-col p-4 gap-2">
                <div class="font-mono text-[10px] uppercase tracking-[0.16em] text-muted-foreground">{{ t('page.about.admin') }}</div>
                <div
                    class="flex flex-row gap-2 items-center cursor-pointer"
                    @click="
                        () => {
                            if (data?.url) {
                                navigateTo(data?.url, { external: true })
                                return
                            }
                            if (data?.email) {
                                navigateTo(`mailto:${data?.email ?? ''}`, { external: true })
                                return
                            }
                            return
                        }
                    "
                >
                    <Avatar class="size-10">
                        <AvatarImage v-if="!!data?.avatar || !!data?.email" :src="data?.avatar || (userAvatar as string)" />
                        <AvatarFallback class="bg-accent font-bold">
                            {{ data?.name?.charAt(0)?.toUpperCase() }}
                        </AvatarFallback>
                    </Avatar>
                    <div class="flex flex-col">
                        <div class="text-md font-semibold">{{ data?.name }}</div>
                        <div class="text-xs opacity-75">{{ data?.email }}</div>
                    </div>
                </div>
            </div>
            <div class="rounded-md bg-card/60 border border-border flex-1 flex flex-col p-4 gap-2">
                <div class="font-mono text-[10px] uppercase tracking-[0.16em] text-muted-foreground">{{ t('page.about.storage') }}</div>
                <div class="text-right flex flex-row items-baseline">
                    <span class="font-mono text-lg tabular-nums">{{ getFileSize(data?.file?.current ?? 0) }}</span>
                    <span class="font-mono text-md text-muted-foreground">/ {{ getFileSize(data?.file?.maximun ?? 0) }}</span>
                </div>
                <Progress class="h-1" :model-value="((data?.file?.current ?? 0) / (data?.file?.maximun ?? 0)) * 100" />
            </div>
        </div>
    </template>
    <template v-if="isLoading">
        <Skeleton class="w-full h-24 rounded-lg" />
    </template>
    <template v-else>
        <div class="rounded-md bg-card/60 border border-border flex flex-col p-4 gap-3">
            <div class="font-mono text-[10px] uppercase tracking-[0.16em] text-muted-foreground">{{ t('page.about.enabledFeatures') }}</div>
            <div v-if="featureMeta.length" class="flex flex-row flex-wrap gap-2">
                <div
                    v-for="feature in featureMeta"
                    :key="feature.key"
                    class="flex flex-row items-center gap-2 rounded-full border border-border bg-card/60 px-2 py-1 text-sm font-medium"
                >
                    <div class="flex size-6 items-center justify-center rounded-full" :style="feature.style">
                        <component :is="feature.icon" class="size-3.5" />
                    </div>
                    <span>{{ feature.label }}</span>
                </div>
            </div>
            <div v-else class="text-sm opacity-75">
                {{ t('page.about.enabledFeaturesEmpty') }}
            </div>
        </div>
    </template>
    <template v-if="isLoading">
        <Skeleton class="w-full h-16 rounded-lg" />
    </template>
    <template v-else>
        <div v-if="data?.content" class="rounded-md bg-card/60 border border-border flex flex-col px-4 py-1 gap-2">
            <Accordion type="single" collapsible>
                <AccordionItem value="about">
                    <AccordionTrigger>
                        <span class="font-semibold">{{ t('page.about.about') }}</span>
                    </AccordionTrigger>
                    <AccordionContent>
                        <MarkdownRender class="max-w-full" :markdown="renderI18n(data?.content ?? {}, 'en', locale) ?? ''" />
                    </AccordionContent>
                </AccordionItem>
            </Accordion>
        </div>
    </template>
</template>
