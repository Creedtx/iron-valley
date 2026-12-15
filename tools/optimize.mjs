// Post-process a Blender GLB for the game: weld duplicate vertices, quantize
// attributes (KHR_mesh_quantization, read natively by three.js GLTFLoader),
// optionally meshopt-compress, then validate with the Khronos validator.
//
//   node tools/optimize.mjs <in.glb> <out.glb> [--meshopt] [--resample] [--hd <mask.png> <normal.png>]
//
// --resample (characters keyed on every frame): drops the keys a straight line between their neighbours gives
// back (gltf-transform resample), so the slow clips stay small while the walk and run keep every frame.
//
// --hd (HD models, blender/ivlib/hd.py): attaches the baked mask (R occlusion, G wear, B grime) as the
// occlusionTexture and the normal map as the normalTexture of IV_Paint and IV_Metal, as WebP (EXT_texture_webp;
// half the bytes of JPEG here; --px-mask/--px-normal and --q-mask/--q-normal set size and quality), and keeps
// 12-bit texture coordinates so the bakes line up with their islands.
//
// Prints one JSON line: { inBytes, outBytes, errors, warnings }.
import fs from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { dedup, prune, weld, quantize, meshopt, resample } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import validator from 'gltf-validator';

const [inPath, outPath, ...flags] = process.argv.slice(2);
const useMeshopt = flags.includes('--meshopt');
const hdAt = flags.indexOf('--hd'), hd = hdAt >= 0 ? flags.slice(hdAt + 1, hdAt + 3) : null;
const flagVal = (k, d) => { const i = flags.indexOf(k); return i >= 0 ? flags[i + 1] : d; };

await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder,
});
const doc = await io.read(inPath);

const texReport = [];
if (hd) {
  const sharp = (await import('sharp')).default;
  // mask: R occlusion, G wear (the detailed one, so it rides in the full-resolution luma of the lossy WebP),
  // B grime; normal map: tangent space, OpenGL (+Y) convention, as glTF wants
  const q = { mask:+flagVal('--q-mask', 82), normal:+flagVal('--q-normal', 80) }, px = { mask:+flagVal('--px-mask', 512), normal:+flagVal('--px-normal', 1024) };
  const webp = async (p, quality, size) => sharp(p).resize(size, size, { kernel:'lanczos3' }).webp({ quality, smartSubsample:true, effort:6 }).toBuffer();
  const mk = async (name, p, quality, size) => { const buf = await webp(p, quality, size); texReport.push({ name, px:size, kib:+(buf.length / 1024).toFixed(1) });
    return doc.createTexture(name).setImage(new Uint8Array(buf)).setMimeType('image/webp').setURI(name + '.webp'); };
  doc.createExtension(EXTTextureWebP).setRequired(true);
  const mask = await mk('hd_mask', hd[0], q.mask, px.mask), normal = await mk('hd_normal', hd[1], q.normal, px.normal);
  let n = 0;
  for (const m of doc.getRoot().listMaterials()) if (/^IV_(Paint|Metal)/.test(m.getName())) {
    m.setOcclusionTexture(mask).setOcclusionStrength(1); m.setNormalTexture(normal).setNormalScale(1);
    m.getOcclusionTextureInfo().setTexCoord(0); m.getNormalTextureInfo().setTexCoord(0); n++; }
  if (!n) { console.error('--hd: no IV_Paint or IV_Metal material'); process.exit(3); }
}
// any other PNG (decal sheets): WebP for HD models (already required), else palette-quantised PNG
for (const t of doc.getRoot().listTextures()) if (t.getMimeType() === 'image/png' && t.getImage().byteLength > 8192) {
  const sharp = (await import('sharp')).default;
  const buf = hd ? await sharp(Buffer.from(t.getImage())).webp({ quality:+flagVal('--q-decal', 88), smartSubsample:true, effort:6 }).toBuffer()
    : await sharp(Buffer.from(t.getImage())).png({ palette:true, quality:90, effort:10, compressionLevel:9 }).toBuffer();
  if (buf.length < t.getImage().byteLength) { t.setImage(new Uint8Array(buf)); if (hd) t.setMimeType('image/webp').setURI((t.getName() || 'decals') + '.webp'); }
  texReport.push({ name:t.getName() || t.getURI(), kib:+(t.getImage().byteLength / 1024).toFixed(1) });
}

// Keep a copy of every node name: the game looks up blades, wheels and
// anchors by name, so pruning must never drop an empty node.
if (flags.includes('--resample')) await doc.transform(resample({ tolerance:+flagVal('--resample-tol', 2e-4) }));
await doc.transform(
  dedup(),
  prune({ keepLeaves: true, keepAttributes: true }),
  quantize({ quantizePosition: +flagVal('--pos-bits', 14), quantizeNormal: 8, quantizeColor: 8, quantizeTexcoord: +flagVal('--uv-bits', hd ? 12 : 10), quantizeWeight: 8 }),
  weld(),
);
if (useMeshopt) await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'high' }));

await io.write(outPath, doc);
const bytes = new Uint8Array(fs.readFileSync(outPath));
const report = await validator.validateBytes(bytes, { maxIssues: 50 });
const issues = report.issues;
const out = {
  inBytes: fs.statSync(inPath).size, outBytes: bytes.length,
  errors: issues.numErrors, warnings: issues.numWarnings, textures: texReport,
  messages: issues.messages.filter(m => m.severity <= 1).slice(0, 8).map(m => `${m.code}: ${m.message} @ ${m.pointer}`),
};
console.log(JSON.stringify(out));
if (issues.numErrors) process.exit(2);
