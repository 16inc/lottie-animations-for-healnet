import { defineConfig } from 'vite';
export default defineConfig({ root: import.meta.dirname, base: './', resolve: { preserveSymlinks: true, dedupe: ['three'] }, server: { fs: { strict: false } }, build: { outDir: 'dist', assetsInlineLimit: 0, chunkSizeWarningLimit: 9000, target: 'esnext', minify: false } });
