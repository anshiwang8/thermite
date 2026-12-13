// Standalone WASI runner for the portable decoder tests. No directories or network are exposed.
import { readFile } from 'node:fs/promises';
import { WASI } from 'node:wasi';

const [image, ...args] = process.argv.slice(2);
if (!image || !image.endsWith('.wasm')) throw Error('Expected a compiled decoder.wasm as first argument');
const wasi = new WASI({version: 'preview1', args: ['decoder', ...args], env: {}, preopens: {}});
const {instance} = await WebAssembly.instantiate(await readFile(image), wasi.getImportObject());
process.exitCode = wasi.start(instance);
