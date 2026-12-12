import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';

const object = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
function freezeTree(v) {
  if (v !== null && typeof v === 'object') {
    Object.values(v).forEach(freezeTree);
    Object.freeze(v);
  }
  return v;
}

// A Number that looks integral may have rounded from a different decimal value
// (including a tiny nonzero value rounded to zero). Compare decimal digits,
// without constructing an attacker-sized power or changing ordinary fractions.
function isExactIntegerToken(token, number) {
  if (!Number.isSafeInteger(number)) return false;
  const [mantissa, exponent = '0'] = token.toLowerCase().split('e');
  const [whole, fraction = ''] = mantissa.replace(/^-/, '').split('.');
  const digits = (whole + fraction).replace(/^0+/, '');
  if (!digits) return number === 0;
  const coefficient = digits.replace(/0+$/, '');
  const power = Number(exponent) - fraction.length + digits.length - coefficient.length;
  const expected = String(Math.abs(number));
  return Number.isSafeInteger(power) && power >= 0 && coefficient.length + power === expected.length
    && coefficient + '0'.repeat(power) === expected;
}

/** Parse one UTF-8 JSON object, preserving bytes outside this function.
 * JSON.parse alone cannot detect duplicate names. Names are decoded before the
 * per-object duplicate check, so escaped aliases are also rejected.
 * Implementation numeric boundary: numbers must be finite, and integer-valued
 * results must exactly match their tokens within the safe JavaScript integer
 * range. Ordinary nonintegral numbers retain JavaScript Number semantics.
 */
function strictParseDetailBody(bytes) {
  if (!(bytes instanceof Uint8Array)) throw new TypeError('strictParse requires UTF-8 bytes (Uint8Array/Buffer).');
  const source = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
  let p = 0;
  const fail = (message) => { throw new SyntaxError(`${message} at character ${p}.`); };
  const whitespace = () => { while (p < source.length && /[\x20\t\r\n]/.test(source[p])) p++; };
  function string() {
    const start = p++;
    while (p < source.length) {
      if (source[p] === '"') {
        p++;
        return JSON.parse(source.slice(start, p));
      }
      if (source[p] === '\\') p += 2;
      else p++;
    }
    return fail('Unterminated JSON string');
  }
  function value() {
    whitespace();
    if (source[p] === '"') return string();
    if (source[p] === '{') {
      p++; whitespace();
      const result = {}; const names = new Set();
      if (source[p] === '}') { p++; return result; }
      while (p < source.length) {
        if (source[p] !== '"') fail('Expected an object key');
        const key = string();
        if (names.has(key)) fail(`Duplicate JSON key ${JSON.stringify(key)}`);
        names.add(key); whitespace();
        if (source[p++] !== ':') fail('Expected colon');
        const child = value();
        Object.defineProperty(result, key, { value: child, enumerable: true, writable: true, configurable: true });
        whitespace();
        if (source[p] === '}') { p++; return result; }
        if (source[p++] !== ',') fail('Expected object comma or closing brace');
        whitespace();
      }
      return fail('Unterminated JSON object');
    }
    if (source[p] === '[') {
      p++; whitespace(); const result = [];
      if (source[p] === ']') { p++; return result; }
      while (p < source.length) {
        result.push(value()); whitespace();
        if (source[p] === ']') { p++; return result; }
        if (source[p++] !== ',') fail('Expected array comma or closing bracket');
      }
      return fail('Unterminated JSON array');
    }
    for (const [literal, parsed] of [['true', true], ['false', false], ['null', null]]) {
      if (source.startsWith(literal, p)) { p += literal.length; return parsed; }
    }
    const token = /^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(source.slice(p));
    if (token) {
      p += token[0].length; const number = Number(token[0]);
      if (!Number.isFinite(number)) fail('Number is outside the finite supported JSON range');
      if (Number.isInteger(number) && !isExactIntegerToken(token[0], number)) fail('Numeric token cannot be represented as an exact safe integer without precision loss');
      return number;
    }
    return fail('Invalid JSON value');
  }
  const result = value(); whitespace();
  if (p !== source.length) fail('Trailing JSON content');
  if (!object(result)) fail('Root must be one JSON object');
  return result;
}

export const SCHEMA = freezeTree(strictParse(readFileSync(new URL('../schema/contract.json', import.meta.url))));
export const VERSIONS = freezeTree(Object.fromEntries(Object.entries(SCHEMA.definitions.Versions.properties).map(([key, spec]) => [key, spec.const])));
export const CATALOG = SCHEMA.definitions.ModelInput.properties.review_catalog.const;
export const SUMMARY_FIELDS = Object.freeze(['goal', 'background', 'expected_result', 'use_context', 'scope_in', 'scope_out', 'key_conditions', 'done_criteria']);

// Deliberately a fail-closed subset for the unchanged P1 schema, NOT a general
// Draft-07 validator. No format, remote refs, boolean/tuple schemas, coercion,
// defaults, additional-property removal, or unknown-keyword ignoring.
// description is a string annotation only; it never supplies or relaxes a constraint.
const KEYWORDS = new Set(['$schema', 'title', 'description', 'definitions', '$ref', 'type', 'const', 'enum',
  'minLength', 'pattern', 'minimum', 'properties', 'required', 'additionalProperties',
  'items', 'minItems', 'anyOf', 'oneOf', 'allOf', 'if', 'then']);
const TYPES = new Set(['null', 'boolean', 'object', 'array', 'string', 'integer', 'number']);
function resolve(reference, root) {
  const match = typeof reference === 'string' && /^#\/definitions\/([^/~]+)$/.exec(reference);
  return match && object(root.definitions) && Object.hasOwn(root.definitions, match[1]) ? root.definitions[match[1]] : undefined;
}
function audit(schema, root, path, errors, seen, active = new Set()) {
  if (!object(schema)) { errors.push(`${path}: unsupported non-object schema.`); return; }
  if (active.has(schema)) { errors.push(`${path}: recursive schema is unsupported.`); return; }
  if (seen.has(schema)) return;
  seen.add(schema);
  active.add(schema);
  for (const [key, value] of Object.entries(schema)) {
    if (!KEYWORDS.has(key)) { errors.push(`${path}: unsupported schema keyword ${key}.`); continue; }
    if (key === '$ref') {
      const target = resolve(value, root);
      if (!target) errors.push(`${path}: unsupported or missing reference ${String(value)}.`);
      else audit(target, root, `${path}.$ref`, errors, seen, active);
    } else if (key === '$schema' && value !== 'http://json-schema.org/draft-07/schema#') errors.push(`${path}: unsupported schema dialect.`);
    else if (['title', 'description'].includes(key) && typeof value !== 'string') errors.push(`${path}.${key}: expected string.`);
    else if (key === 'type' && !TYPES.has(value)) errors.push(`${path}.type: unsupported type.`);
    else if (['minLength', 'minItems'].includes(key) && (!Number.isInteger(value) || value < 0)) errors.push(`${path}.${key}: expected nonnegative integer.`);
    else if (key === 'minimum' && (typeof value !== 'number' || !Number.isFinite(value))) errors.push(`${path}.minimum: expected finite number.`);
    else if (key === 'additionalProperties' && typeof value !== 'boolean') errors.push(`${path}.additionalProperties: only boolean form supported.`);
    else if (key === 'required' && (!Array.isArray(value) || value.some((v) => typeof v !== 'string') || new Set(value).size !== value.length)) errors.push(`${path}.required: expected unique string array.`);
    else if (key === 'enum' && (!Array.isArray(value) || !value.length)) errors.push(`${path}.enum: expected nonempty array.`);
    else if (key === 'pattern') {
      try { if (typeof value !== 'string') throw new Error(); new RegExp(value, 'u'); }
      catch { errors.push(`${path}.pattern: unsupported regular expression.`); }
    } else if (['properties', 'definitions'].includes(key)) {
      if (!object(value)) errors.push(`${path}.${key}: expected schema map.`);
      else for (const [name, child] of Object.entries(value)) audit(child, root, `${path}.${key}.${name}`, errors, seen, active);
    } else if (['anyOf', 'oneOf', 'allOf'].includes(key)) {
      if (!Array.isArray(value) || !value.length) errors.push(`${path}.${key}: expected nonempty schema array.`);
      else value.forEach((child, i) => audit(child, root, `${path}.${key}[${i}]`, errors, seen, active));
    } else if (['items', 'if', 'then'].includes(key)) audit(value, root, `${path}.${key}`, errors, seen, active);
  }
  active.delete(schema);
}
function matchesType(type, value) {
  if (type === 'null') return value === null;
  if (type === 'array') return Array.isArray(value);
  if (type === 'object') return object(value);
  if (type === 'integer') return Number.isSafeInteger(value);
  if (type === 'number') return typeof value === 'number' && Number.isFinite(value);
  return typeof value === type;
}
function validate(schema, value, root, path, errors, ancestors = new Set()) {
  // P1 has no recursive schemas; reject a recursive schema rather than loop.
  if (ancestors.has(schema)) { errors.push(`${path}: recursive schema is unsupported.`); return; }
  const next = new Set(ancestors).add(schema);
  if (schema.$ref) validate(resolve(schema.$ref, root), value, root, path, errors, next);
  if (schema.type && !matchesType(schema.type, value)) { errors.push(`${path}: expected ${schema.type}.`); return; }
  if (Object.hasOwn(schema, 'const') && !isDeepStrictEqual(value, schema.const)) errors.push(`${path}: fixed const value differs.`);
  if (schema.enum && !schema.enum.some((item) => isDeepStrictEqual(item, value))) errors.push(`${path}: value is outside enum.`);
  if (typeof value === 'string') {
    if (schema.minLength !== undefined && [...value].length < schema.minLength) errors.push(`${path}: string is too short.`);
    if (schema.pattern && !new RegExp(schema.pattern, 'u').test(value)) errors.push(`${path}: pattern mismatch.`);
  }
  if (typeof value === 'number' && schema.minimum !== undefined && value < schema.minimum) errors.push(`${path}: below minimum.`);
  if (Array.isArray(value)) {
    if (schema.minItems !== undefined && value.length < schema.minItems) errors.push(`${path}: too few items.`);
    if (schema.items) value.forEach((item, i) => validate(schema.items, item, root, `${path}[${i}]`, errors, next));
  }
  if (object(value)) {
    for (const name of schema.required ?? []) if (!Object.hasOwn(value, name)) errors.push(`${path}.${name}: required field missing.`);
    for (const [name, child] of Object.entries(value)) {
      if (schema.properties && Object.hasOwn(schema.properties, name)) validate(schema.properties[name], child, root, `${path}.${name}`, errors, next);
      else if (schema.additionalProperties === false) errors.push(`${path}.${name}: additional key forbidden.`);
    }
  }
  for (const child of schema.allOf ?? []) validate(child, value, root, path, errors, next);
  for (const combinator of ['anyOf', 'oneOf']) {
    if (!schema[combinator]) continue;
    const branches = schema[combinator].map((child) => {
      const issues = []; validate(child, value, root, path, issues, next); return issues;
    });
    const passed = branches.filter((issues) => !issues.length).length;
    if ((combinator === 'anyOf' && passed === 0) || (combinator === 'oneOf' && passed !== 1)) {
      errors.push(`${path}: ${combinator} matched ${passed} branches.`);
      if (!passed) errors.push(...branches.sort((a, b) => a.length - b.length)[0]);
    }
  }
  if (schema.if) {
    const conditionErrors = []; validate(schema.if, value, root, path, conditionErrors, next);
    if (!conditionErrors.length && schema.then) validate(schema.then, value, root, path, errors, next);
  }
}

/** definition: a P1 definition name or schema object (SCHEMA for six roots).
 * Returns diagnostics without changing value. Audits all branches first, even
 * branches not selected by the value, so unsupported constraints fail closed.
 * Integer types are limited to safe JavaScript integers; P1 assets stay unchanged.
 */
function shapeErrorsDetailBody(definition, value) {
  let schema = definition;
  if (typeof definition === 'string') {
    if (!Object.hasOwn(SCHEMA.definitions, definition)) return [`$schema: unknown definition ${definition}.`];
    schema = SCHEMA.definitions[definition];
  }
  const root = object(schema) && Object.hasOwn(schema, 'definitions') ? schema : SCHEMA;
  const errors = [];
  try {
    audit(schema, root, '$schema', errors, new Set());
    if (!errors.length) validate(schema, value, root, '$', errors);
  } catch (error) { errors.push(`$schema: unable to validate safely: ${error.message}`); }
  return errors;
}

export function strictParse(...args){return detailSync('json.strict_parse',()=>strictParseDetailBody(...args));}

export function shapeErrors(...args){return detailSync('schema.shape',()=>shapeErrorsDetailBody(...args));}
