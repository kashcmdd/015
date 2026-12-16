import { LucideShare, LucideArrowRightLeft, LucideLanguages } from '@lucide/vue'
import useMyAppConfig from '@/composables/useMyAppConfig'
import type { FileHandleKey, TextHandleKey } from '../components/Preprocessing/types'

export type FeatureKey = FileHandleKey | TextHandleKey

export type FeatureMeta = {
    key: FeatureKey
    label: string
    icon: any
}

const allFeatureMeta = (t: (key: string) => string): FeatureMeta[] => [
    {
        key: 'file-share',
        label: t('page.upload.file.handleType.file-share'),
        icon: LucideShare,
    },
    {
        key: 'file-image-convert',
        label: t('page.upload.file.handleType.file-image-convert'),
        icon: LucideArrowRightLeft,
    },
    {
        key: 'text-share',
        label: t('page.upload.text.handleType.text-share'),
        icon: LucideShare,
    },
    {
        key: 'text-translate',
        label: t('page.upload.text.handleType.text-translate'),
        icon: LucideLanguages,
    },
]

export function useFeatureMeta() {
    const { t } = useI18n()
    const appConfig = useMyAppConfig()
    const builtInFeatureKeys: FeatureKey[] = ['text-translate']

    return computed(() => {
        const enabledKeys = appConfig.value?.features ?? []
        const result = allFeatureMeta(t).filter((meta) => enabledKeys.includes(meta.key) || builtInFeatureKeys.includes(meta.key))
        return result.map((meta) => ({ ...meta, style: { backgroundColor: 'rgba(134, 216, 198, 0.14)', color: '#86d8c6' } }))
    })
}
