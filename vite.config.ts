import { defineConfig, type Plugin } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { fileURLToPath } from 'url'
import { work } from './src/work'

const SITE = 'https://www.shreyascloud.tech'
const attr = (s: string) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')

// Link previews (LinkedIn, X, Slack) don't run JavaScript, so each project page gets its own
// static copy of index.html with its title, description and URL already in the tags.
function projectPages(): Plugin {
  return {
    name: 'project-pages',
    apply: 'build',
    enforce: 'post', // after Vite's own HTML plugin has put index.html in the bundle
    generateBundle(_, bundle) {
      const page = bundle['index.html']
      if (page?.type !== 'asset') return this.error('project-pages: index.html is not in the bundle')
      const html = String(page.source)
      for (const p of work) {
        const url = `${SITE}/work/${p.slug}`, title = attr(`${p.name} · Shreyas Namdeo`), text = attr(p.text)
        const out = html
          .replace(/<title>.*?<\/title>/, `<title>${title}</title>`)
          .replace(/(<meta name="description" content=")[^"]*/, `$1${text}`)
          .replace(/(<meta property="og:url" content=")[^"]*/, `$1${url}`)
          .replace(/(<meta property="og:title" content=")[^"]*/, `$1${title}`)
          .replace(/(<meta property="og:description" content=")[^"]*/, `$1${text}`)
          .replace(/(<link rel="canonical" href=")[^"]*/, `$1${url}`)
        if (out.split(url).length !== 3 || !out.includes(`<title>${title}`)) this.error(`project-pages: a tag in index.html changed shape (${p.slug})`)
        this.emitFile({ type: 'asset', fileName: `work/${p.slug}.html`, source: out })
      }
    },
  }
}

export default defineConfig({
  plugins: [tailwindcss(), react(), projectPages()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
})
