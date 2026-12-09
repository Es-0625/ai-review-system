import { createHash } from 'node:crypto';
import { mkdirSync, readdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

export const asBytes = value => {
  if (typeof value === 'string') return Buffer.from(value, 'utf8');
  if (value instanceof Uint8Array) return Buffer.from(value);
  throw new TypeError('Exact UTF-8 bytes or a string are required.');
};
export const sha256 = value => createHash('sha256').update(asBytes(value)).digest('hex');

/** Each record is an exclusively created file. Existing records are never rewritten. */
export class ArtifactStore {
  constructor(directory) {
    this.directory = resolve(directory);
    mkdirSync(this.directory, { recursive: true });
    this.sequence = readdirSync(this.directory).reduce((n, name) => Math.max(n, Number(name.match(/^(\d+)-/)?.[1] ?? 0)), 0);
  }
  writeBytes(kind, value, extension = 'bin') {
    if (!/^[a-z][a-z0-9-]*$/.test(kind) || !/^[a-z]+$/.test(extension)) throw new TypeError('Unsafe artifact label.');
    const data = asBytes(value);
    for (;;) {
      const record_ref = join(this.directory, `${String(++this.sequence).padStart(6, '0')}-${kind}.${extension}`);
      try {
        writeFileSync(record_ref, data, { flag: 'wx' });
        return { record_ref, sha256: sha256(data), bytes: data.length };
      } catch (error) { if (error.code !== 'EEXIST') throw error; }
    }
  }
  append(kind, value) { return this.writeBytes(kind, JSON.stringify(value, null, 2) + '\n', 'json'); }
}
