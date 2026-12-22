'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
const ja = read('README.md');
const en = read('README.en.md');
const slug = require('../package.json').name;
const base = 'https://ipusiron.github.io/' + slug + '/';
const repo = 'https://github.com/ipusiron/' + slug;

test('the Japanese README supplies Day140 metadata to Hacking Lab Online', () => {
  const match = ja.match(/^<!--\r?\n---\r?\n([\s\S]+?)\r?\n---\r?\n-->/);
  assert.ok(match, 'missing metadata');
  const meta = match[1].replaceAll('\r', '');
  for (const line of [
    'id: day140', 'slug: ' + slug, 'title: "Zodiac Cipher Solver\'s Desk"',
    'difficulty: 2', 'hub: true', 'repo_url: "' + repo + '"', 'demo_url: "' + base + '"'
  ]) assert.ok(meta.split('\n').includes(line), line);
  for (const key of ['category_ja', 'category_en', 'tags']) assert.ok(meta.includes(key + ':\n  - '));
  for (const key of ['description_ja', 'description_en', 'subtitle_ja', 'subtitle_en']) {
    assert.match(meta, new RegExp('^' + key + ': ".+"$', 'm'));
  }
});

test('readers can switch guides and find the same sections in the same order', () => {
  assert.ok(ja.includes('[English](README.en.md)'));
  assert.ok(en.startsWith('English · [日本語](README.md)'));
  assert.doesNotMatch(en.slice(en.indexOf('\n')), /[\u3040-\u30ff\u4e00-\u9fff]/);
  const sections = doc => [...doc.matchAll(/^## (\S+) /gm)].map(m => m[1]);
  assert.ok(sections(ja).length > 0);
  assert.deepEqual(sections(ja), sections(en));
});

for (const [language, doc] of Object.entries({ja, en})) {
  test(language + ' links to the demo, matching screenshots and actual files', () => {
    assert.ok(doc.includes(base + '?lang=' + language));
    assert.ok(doc.includes(repo));
    assert.ok(doc.includes('(LICENSE)'));
    for (const shot of ['cover', 'desk', 'case', 'mobile']) {
      assert.ok(doc.includes('(assets/' + language + '/' + shot + '.png)'), shot);
    }
    for (const [, link] of doc.matchAll(/\]\(([^)\s]+)\)/g)) {
      if (link.startsWith('https://') || link.startsWith('http://127.0.0.1:')) continue;
      assert.doesNotMatch(link, /^(?:\/|[a-z]+:)|\.\./i);
      assert.ok(fs.statSync(path.join(root, link)).isFile(), link);
    }
    for (const file of fs.readdirSync(__dirname).filter(name => name.endsWith('.py'))) {
      assert.ok(doc.includes('python -B tests/' + file), file);
    }
  });

  test(language + ' attributes each of the seven historical images individually', () => {
    const archive = read('archive.js');
    const names = new Set();
    for (const row of doc.split('\n').filter(line => line.includes('commons.wikimedia.org/wiki/File:'))) {
      const [, name] = row.match(/wiki\/File:([^)]+)/);
      assert.ok(archive.includes(name), name);
      assert.ok(row.includes(row.includes('archive/sketch.jpg') ? 'PD-CAGov' : 'PD-US-no-notice'), name);
      names.add(name);
    }
    assert.equal(names.size, 7);
    for (const file of ['z340.jpg', ...fs.readdirSync(path.join(root, 'archive')).map(name => 'archive/' + name)]) {
      assert.ok(doc.includes('(' + file + ')'), file);
    }
  });
}
