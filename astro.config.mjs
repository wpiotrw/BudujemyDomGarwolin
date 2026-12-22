import { defineConfig } from 'astro/config';
export default defineConfig({ site: 'https://domgarwolin.azureme.pl', build: { format: 'directory', inlineStylesheets: 'never' }, compressHTML: false });
