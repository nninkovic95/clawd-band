import { test } from 'node:test';
import assert from 'node:assert/strict';
import { releaseNotes } from './release-notes.mjs';

test('drops the Co-Authored-By trailers and the blank lines before them', () => {
  const message = [
    'Fix the loading bar',
    '',
    'The bar no longer flickers.',
    '',
    'Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>',
    'Co-Authored-By: Codex GPT 6.2 Sol <noreply@openai.com>',
    '',
  ].join('\n');
  assert.equal(releaseNotes(message), 'Fix the loading bar\n\nThe bar no longer flickers.\n');
});

test('turns "Release X.Y.Z: summary" into a capitalised summary', () => {
  const message = [
    'Release 0.4.3: ball and barbell animations, tiled wide bars',
    '',
    'Also: full-width text bars, loading tiles updated in place.',
    '',
    'Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>',
  ].join('\n');
  assert.equal(
    releaseNotes(message),
    'Ball and barbell animations, tiled wide bars\n\nAlso: full-width text bars, loading tiles updated in place.\n',
  );
});

test('keeps a subject that has no Release prefix as it is', () => {
  assert.equal(releaseNotes('fix the bar\n'), 'fix the bar\n');
});
