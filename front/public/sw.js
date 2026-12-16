const CACHE_NAME = 'nitro-share-target-v1'
const META_KEY = '/__share-target__/meta'

self.addEventListener('install', () => {
    self.skipWaiting()
})

self.addEventListener('activate', (event) => {
    event.waitUntil(self.clients.claim())
})

self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url)
    if (event.request.method !== 'POST' || url.pathname !== '/share-target') {
        return
    }
    event.respondWith(
        (async () => {
            const form = await event.request.formData()
            const rawFiles = form.getAll('files').filter((entry) => typeof entry !== 'string')
            const cache = await caches.open(CACHE_NAME)
            await cache.delete(META_KEY)
            const files = []
            for (let index = 0; index < rawFiles.length; index += 1) {
                const file = rawFiles[index]
                const key = `/__share-target__/file-${index}`
                await cache.put(
                    key,
                    new Response(file, {
                        headers: { 'Content-Type': file.type || 'application/octet-stream' },
                    })
                )
                files.push({
                    name: file.name || `shared-${index + 1}`,
                    type: file.type || 'application/octet-stream',
                    key,
                })
            }
            const meta = {
                text: String(form.get('text') || ''),
                title: String(form.get('title') || ''),
                url: String(form.get('url') || ''),
                files,
            }
            await cache.put(
                META_KEY,
                new Response(JSON.stringify(meta), { headers: { 'Content-Type': 'application/json' } })
            )
            const target = files.length > 0 ? '/?type=file&shared=1' : '/?type=text&shared=1'
            return Response.redirect(new URL(target, self.location.origin).href, 303)
        })()
    )
})
