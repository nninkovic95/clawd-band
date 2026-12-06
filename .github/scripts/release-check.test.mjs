import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkRelease } from './release-check.mjs';

const pluginJson = (version) => JSON.stringify({ name: 'clawd-band', version });

test('accepts a tag that matches the plugin version on main', () => {
  assert.deepEqual(checkRelease({ tag: 'v0.4.3', pluginJson: pluginJson('0.4.3'), onMain: true }), { ok: true });
});

test('rejects a tag that differs from the plugin version', () => {
  const result = checkRelease({ tag: 'v0.4.3', pluginJson: pluginJson('0.4.2'), onMain: true });
  assert.deepEqual(result, { ok: false, error: 'Tag v0.4.3 does not match plugin version 0.4.2' });
});

test('rejects a tag that is not vMAJOR.MINOR.PATCH', () => {
  const result = checkRelease({ tag: 'v0.4', pluginJson: pluginJson('0.4'), onMain: true });
  assert.deepEqual(result, { ok: false, error: 'Tag v0.4 is not of the form vMAJOR.MINOR.PATCH' });
});

test('rejects a plugin.json without a version', () => {
  const result = checkRelease({ tag: 'v0.4.3', pluginJson: JSON.stringify({ name: 'clawd-band' }), onMain: true });
  assert.deepEqual(result, { ok: false, error: 'plugin.json has no version' });
});

test('rejects a plugin.json that is not JSON', () => {
  const result = checkRelease({ tag: 'v0.4.3', pluginJson: 'nope', onMain: true });
  assert.deepEqual(result, { ok: false, error: 'plugin.json is not valid JSON' });
});

test('rejects a tagged commit that is not on main', () => {
  const result = checkRelease({ tag: 'v0.4.3', pluginJson: pluginJson('0.4.3'), onMain: false });
  assert.deepEqual(result, { ok: false, error: 'Tagged commit is not on main' });
});
