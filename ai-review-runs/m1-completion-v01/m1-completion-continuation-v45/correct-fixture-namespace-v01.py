"""Correct only the historical-source lookup and relocated byte expectations."""
from pathlib import Path
import difflib,hashlib,json
C=Path(__file__).resolve().parent;W=C.parents[2];P=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'
file=P/'tests/expectations.test.mjs';original=file.read_bytes();text=original.decode('utf-8');newline='\r\n' if '\r\n' in text else '\n'
start=text.index("test('Task4 checker tables are absent from every existing model-facing source'")
end=text.index("test('Task4 real P02 candidate and baseline after-A04 outputs bind to their original sources'",start)
replacement=r'''test('Task4 checker tables are absent from every existing model-facing source', async () => {
  await api();
  const before = json(path.join(c41, 'TASK04-before-v01/before.json'));
  const historicalRoot = path.join(base, 'wholeflow-meaning-boundary-v01');
  const permitted = new Set(['profile.json', 'dependency-files.json', 'source-provenance.json', 'source-files.json', 'tests/policy.test.mjs', 'tests/f01-binding.test.mjs']);
  const retargeted = new Set(['wiring/base-slot-binding.mjs', 'prompt-overlay/source-lock.json', 'prompt-overlay/pins.mjs']);
  const relativeOf = file => {
    const relative = path.relative(historicalRoot, file);
    assert.ok(relative && !path.isAbsolute(relative) && relative !== '..' && !relative.startsWith('..' + path.sep), 'Historical owned source required');
    return relative.split(path.sep).join('/');
  };
  const frozen = relative => {
    const matches = before.sources.filter(row => relativeOf(row.record_ref) === relative);
    assert.equal(matches.length, 1, 'One exact historical relative path required: ' + relative);
    const row = matches[0], raw = fs.readFileSync(row.snapshot);
    assert.equal(rawHash(raw), row.sha256); assert.equal(raw.length, row.bytes);
    return row;
  };
  // Derive expected bytes from immutable snapshots, never from current owned bytes.
  const coordinateJson = new Set(['policy/f01-policy-binding.json', 'policy/f01-prompt-lock.json', 'prompt-overlay/bindings.json', 'prompt-overlay/source-lock.json']);
  const expectedCache = new Map(), active = new Set();
  const expectedDescriptor = relative => {
    const raw = expectedBytes(relative);
    return {record_ref: path.join(root, ...relative.split('/')), sha256: rawHash(raw), bytes: raw.length};
  };
  const relocate = value => {
    if (Array.isArray(value)) return value.map(relocate);
    if (value && typeof value === 'object') {
      if (['record_ref', 'sha256', 'bytes'].every(key => Object.hasOwn(value, key))) {
        const relative = path.relative(historicalRoot, value.record_ref);
        if (relative && !path.isAbsolute(relative) && relative !== '..' && !relative.startsWith('..' + path.sep)) return {...value, ...expectedDescriptor(relative.split(path.sep).join('/'))};
        assert.deepEqual(pin(value.record_ref), {record_ref: value.record_ref, sha256: value.sha256, bytes: value.bytes});
        return structuredClone(value);
      }
      return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, relocate(item)]));
    }
    return value;
  };
  function expectedBytes(relative) {
    if (expectedCache.has(relative)) return expectedCache.get(relative);
    assert.equal(active.has(relative), false, 'Snapshot expectation cycle'); active.add(relative);
    const row = frozen(relative); let raw = fs.readFileSync(row.snapshot);
    if (relative === 'wiring/base-slot-binding.mjs') raw = Buffer.from(raw.toString('utf8')
      .replace("from '../../wholeflow-stage-evaluation-v01/wiring/bindings.mjs'", "from './base-bindings.mjs'")
      .replace('// Task3 retains the original wholeflow wiring identity. Task5 must retarget the\n// wiringRef/WIRING import above; new prompt refs below identify this reader now.', '// Task5 uses the new fixed wholeflow wiring with the existing slot ownership checks.'));
    else if (coordinateJson.has(relative)) raw = Buffer.from(JSON.stringify(relocate(JSON.parse(raw)), null, 2) + '\n');
    else if (relative === 'prompt-overlay/pins.mjs') {
      let exports = 0;
      raw = Buffer.from(raw.toString('utf8').replace(/Object\.freeze\((\{[^\n]+\})\)/gu, (_match, descriptor) => { exports++; return 'Object.freeze(' + JSON.stringify(relocate(JSON.parse(descriptor))) + ')'; }));
      assert.equal(exports, 2, 'Exactly the original binding and source-lock descriptors required');
    }
    active.delete(relative); expectedCache.set(relative, raw); return raw;
  }
  const originalBinding = fs.readFileSync(frozen('wiring/base-slot-binding.mjs').snapshot, 'utf8');
  assert.equal(fs.readFileSync(path.join(root, 'wiring/base-slot-binding.mjs'), 'utf8'), originalBinding
    .replace("from '../../wholeflow-stage-evaluation-v01/wiring/bindings.mjs'", "from './base-bindings.mjs'")
    .replace('// Task3 retains the original wholeflow wiring identity. Task5 must retarget the\n// wiringRef/WIRING import above; new prompt refs below identify this reader now.', '// Task5 uses the new fixed wholeflow wiring with the existing slot ownership checks.'));
  const oldLock = json(frozen('prompt-overlay/source-lock.json').snapshot);
  const expectedLock = relocate(oldLock);
  const ownedBinding = path.join(root, 'wiring/base-slot-binding.mjs');
  assert.equal(expectedLock.sources.filter(row => row.record_ref === ownedBinding).length, 1);
  assert.deepEqual(json(path.join(root, 'prompt-overlay/source-lock.json')), expectedLock);
  assert.deepEqual(fs.readFileSync(path.join(root, 'prompt-overlay/pins.mjs')), expectedBytes('prompt-overlay/pins.mjs'));
  for (const row of before.sources) {
    const relative = relativeOf(row.record_ref), current = path.join(root, ...relative.split('/'));
    frozen(relative);
    if (permitted.has(relative)) continue;
    assert.deepEqual(fs.readFileSync(current), expectedBytes(relative), relative);
    if (!retargeted.has(relative) && !coordinateJson.has(relative)) assert.equal(rawHash(fs.readFileSync(current)), row.sha256, relative);
    if (relative.endsWith('.mjs') && !relative.startsWith('tests/')) assert.doesNotMatch(fs.readFileSync(current, 'utf8'), /checker\/|applied-expectations|scoped-confirmations/u);
  }
});

'''.replace('\n',newline)
updated=text[:start]+replacement+text[end:]
assert text[:start]==updated[:start]
policy=P/'tests/policy.test.mjs';policy_before=policy.read_bytes();policy_text=policy_before.decode('utf-8')
needle="'runtime/preparation-inputs.json', 'runtime/prepare-safe-evaluation.mjs'"
assert policy_text.count(needle)==1 and "'runtime/runtime-selection.json'" not in policy_text
policy_updated=policy_text.replace(needle,"'runtime/preparation-inputs.json', 'runtime/runtime-selection.json', 'runtime/prepare-safe-evaluation.mjs'")
with (C/'FIXTURE-NAMESPACE-DIFF-v01.patch').open('x',encoding='utf-8',newline='\n') as stream:
 stream.write(''.join(difflib.unified_diff(text.splitlines(keepends=True),updated.splitlines(keepends=True),fromfile='r01/tests/expectations.test.mjs',tofile='r02/tests/expectations.test.mjs')))
 stream.write(''.join(difflib.unified_diff(policy_text.splitlines(keepends=True),policy_updated.splitlines(keepends=True),fromfile='r01/tests/policy.test.mjs',tofile='r02/tests/policy.test.mjs')))
file.write_bytes(updated.encode('utf-8'))
policy.write_bytes(policy_updated.encode('utf-8'))
with (C/'FIXTURE-CORRECTION-v01.json').open('x',encoding='utf-8',newline='\n') as stream:
 json.dump(dict(scope='Test-only exact historical namespace, independently relocated snapshot bytes, and additive declaration for the authorized new owned runtime selection',source=str(file),before_sha256=hashlib.sha256(original).hexdigest(),after_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),inventory_source=str(policy),inventory_before_sha256=hashlib.sha256(policy_before).hexdigest(),inventory_after_sha256=hashlib.sha256(policy.read_bytes()).hexdigest(),added_required_path='runtime/runtime-selection.json',all_prior_88_paths_retained=True,named_check_unchanged=True,permitted_categories_unchanged=True,leakage_expression_unchanged=True,current_bytes_used_as_expected=False,product_code_changed=False),stream,indent=2);stream.write('\n')
print('Corrected historical fixture mapping and added the one authorized runtime selection to the exact required inventory.')
