<script setup lang="ts">
import { Button } from '@/components/ui/button'
const props = defineProps<{
    title?: string
    showBackButton?: boolean
}>()
const router = useRouter()
</script>

<template>
    <div class="w-full rounded-lg border border-border bg-card/85 p-5 shadow-[0_1px_0_rgba(255,255,255,0.03),0_12px_32px_rgba(0,0,0,0.35)] lg:w-200">
        <div v-if="title" class="mb-4 flex flex-row items-center justify-between gap-3 border-b border-border pb-3">
            <h1 class="font-display text-2xl font-normal tracking-wide">{{ title }}</h1>
            <Button
                v-if="!!showBackButton"
                variant="outline"
                class="border-input bg-transparent hover:bg-accent"
                size="icon"
                @click="
                    () => {
                        router.push('/')
                    }
                "
            >
                <LucideHome class="size-4" />
            </Button>
        </div>
        <slot />
    </div>
</template>
