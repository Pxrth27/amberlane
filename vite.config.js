import { defineConfig } from 'vite'
// Finished light maps and photos are written into public/ while the site is open; they must not reload the page.
export default defineConfig({ server: { watch: { ignored: ['**/public/walk/**', '**/public/images/shops/**', '**/_work/**', '**/before-after/**', '**/blender/**'] } } })
