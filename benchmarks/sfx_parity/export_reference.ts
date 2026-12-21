// Exports the SFX Studio presets and reference renders from the ORIGINAL TypeScript engine.
// Run from a folder next to the SFX Studio sources (../sfxzip in the original run):
//   npx -y esbuild@0.24.0 export_reference.ts --bundle --platform=node --outfile=export.js && node export.js
import {PRESET_CATALOG} from '../sfxzip/presets/catalog';
import {sanitizeSfxParams} from '../sfxzip/audio/sanitizer';
import {synthesizeSfxPcm} from '../sfxzip/audio/dspCore';
import {writeFileSync} from 'fs';

const presets = PRESET_CATALOG.map((p) => ({
  id: p.id, name: p.name, category: p.category, style: p.style, description: p.description,
  params: sanitizeSfxParams(p.params),
}));
writeFileSync('sfx_presets.json', JSON.stringify(presets));
const ref: Record<string, number[][]> = {};
for (const p of presets) {
  const r = synthesizeSfxPcm(p.params, 48000);
  ref[p.id] = [0, 1].map((c) => Array.from(r.channels[c]).filter((_, i) => i % 97 === 0).map((v) => Math.round(v * 1e5) / 1e5));
}
writeFileSync('reference_all.json', JSON.stringify(ref));
