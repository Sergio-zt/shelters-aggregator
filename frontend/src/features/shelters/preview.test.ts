import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createTranslator } from '../../i18n/catalog';
import { createPreviewState } from './preview';
const t = createTranslator('uk');
test('ordinary and unknown URLs do not initialize demo overlays or selected records', () => {
  for (const name of [null, 'unknown', 'constructor', '__proto__']) {
    const state = createPreviewState(name, t);
    assert.equal(state.overlay, null);
    assert.equal(state.selectedId, null);
    assert.equal(state.searching, false);
    assert.equal(state.query, '');
  }
});
test('feedback and search previews keep independent localized initial states', () => {
  const feedback = createPreviewState('feedback-ready', t);
  assert.equal(feedback.overlay, 'feedback');
  assert.equal(feedback.feedbackShelterId, 'metro-zhytomyrska');
  assert.equal(feedback.feedbackName, t('feedback.exampleName'));
  assert.equal(feedback.feedbackError, false);
  const empty = createPreviewState('search-empty', t);
  assert.equal(empty.searching, true);
  assert.equal(empty.query, 'Zzzzz');
  assert.equal(empty.feedbackName, '');
});
