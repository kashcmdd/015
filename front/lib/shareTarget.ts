const CACHE_NAME = 'nitro-share-target-v1'
const META_KEY = '/__share-target__/meta'

type SharedMeta = {
    text?: string
    title?: string
    url?: string
    files?: { name: string; type: string; key: string }[]
}

export async function consumeShared(): Promise<{ files: File[]; text: string }> {
    if (typeof caches === 'undefined') {
        return { files: [], text: '' }
    }
    const cache = await caches.open(CACHE_NAME)
    const metaRes = await cache.match(META_KEY)
    if (!metaRes) {
        return { files: [], text: '' }
    }
    let meta: SharedMeta = {}
    try {
        meta = (await metaRes.json()) as SharedMeta
    } catch {
        meta = {}
    }
    await cache.delete(META_KEY)
    const files: File[] = []
    for (const entry of meta.files ?? []) {
        const res = await cache.match(entry.key)
        if (!res) continue
        const blob = await res.blob()
        files.push(new File([blob], entry.name || 'shared-file', { type: entry.type || blob.type || 'application/octet-stream' }))
        await cache.delete(entry.key)
    }
    const text = [meta.title, meta.text, meta.url].filter(Boolean).join('\n').trim()
    return { files, text }
}
