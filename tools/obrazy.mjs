// Zamienia obrazy z katalogu obrazy/ na AVIF i WebP (800 i 1600 px) w public/img i zapisuje wymiary.
import sharp from 'sharp'; import { readdirSync, mkdirSync, writeFileSync, existsSync } from 'node:fs';
mkdirSync('public/img', { recursive: true }); const out = {}; sharp.concurrency(1);
for (const f of readdirSync('obrazy').sort()) {
  const n = f.replace(/\.\w+$/, ''), m = await sharp('obrazy/' + f).metadata(), s = m.width > 1000 ? [800, Math.min(1600, m.width)] : [m.width];
  out[n] = { w: m.width, h: m.height, s };
  for (const w of s) { const p = `public/img/${n}-${w}`, im = () => sharp('obrazy/' + f).resize({ width: w });
    if (!existsSync(p + '.webp')) await im().webp({ quality: 80 }).toFile(p + '.webp');
    if (!existsSync(p + '.avif')) await im().avif({ quality: 55, effort: 2 }).toFile(p + '.avif'); }
}
writeFileSync('src/data/obrazy.json', JSON.stringify(out)); console.log(Object.keys(out).length, 'obrazów');
