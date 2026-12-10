export function evidenceFaults(minimal, detailed) {
  const fakeStream = bytes => ({bytes, sha256: '0'.repeat(64)});
  const relabel = (raw, cell_id) => ({...raw, cell: {...raw.cell, cell_id}});
  const truncatedPins = Object.fromEntries(Object.entries(minimal.pins).map(([stage, pins]) => [stage, pins.slice(0, 1)]));
  const injectFlag = argv => ['--test-only', ...argv];
  return [
    ['reuse-m-slot', relabel(minimal, 'H04-M2'), 'CAPTURE_SLOT_IDENTITY'],
    ['reuse-d-slot', relabel(detailed, 'H03-D2'), 'CAPTURE_SLOT_IDENTITY'],
    ['unexpected-argv-prefix', {...minimal, outer: {
      ...minimal.outer, argv: injectFlag(minimal.outer.argv),
      events: minimal.outer.events.map(row => row.event === 'spawn.request' ? {...row, argv: injectFlag(row.argv)} : row),
    }}, 'CAPTURE_ARGV_MISMATCH'],
    ['contradictory-streams', {...minimal, outer: {...minimal.outer, stdout: fakeStream(0), stderr: fakeStream(5)}}, 'CAPTURE_STREAM_MISMATCH'],
    ['truncated-pins', {...minimal, pins: truncatedPins}, 'PRESERVATION_ANCHOR_MISMATCH'],
  ];
}
