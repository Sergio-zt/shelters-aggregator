import { test } from 'node:test';
import assert from 'node:assert/strict';
import { resolveApiMode } from './mode';

test('missing or unexpected API mode never enables fictional data', () => {
  for (const value of [
    undefined,
    null,
    '',
    'http',
    'production',
    'MOCK',
    ' mock ',
  ]) {
    assert.equal(resolveApiMode(value), 'http');
  }
  assert.equal(resolveApiMode('mock'), 'mock');
});
