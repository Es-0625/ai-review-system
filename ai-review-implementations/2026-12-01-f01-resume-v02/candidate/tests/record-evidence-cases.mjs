import { recordEvidenceCases } from './evidence-fixtures.mjs';

if (process.argv.length !== 3) {
  console.error('Usage: node tests/record-evidence-cases.mjs <new-output-directory>');
  process.exitCode = 2;
} else {
  try {
    const { manifest, artifact } = await recordEvidenceCases(process.argv[2]);
    console.log(JSON.stringify({ cases: manifest.cases, expected_matches: manifest.expected_matches, automatic_passed: manifest.automatic_passed, expected_rejections: manifest.expected_rejections, actual_model_calls: 0, semantic: 'not_run', manifest: artifact }, null, 2));
  } catch (error) {
    console.error(error.code === 'EEXIST' ? 'Refusing to overwrite or resume an existing recording directory.' : error.stack);
    process.exitCode = 1;
  }
}
