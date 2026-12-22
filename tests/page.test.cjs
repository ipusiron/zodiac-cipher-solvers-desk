'use strict';
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
const page = read('index.html');
const slug = require('../package.json').name;
const base = 'https://ipusiron.github.io/' + slug + '/';

test('Pages and social cards point to the same public directory', () => {
  assert.ok(page.includes('rel="canonical" href="' + base + '"'));
  for (const [name, value] of Object.entries({
    url: base, image: base + 'assets/screenshot.png',
    'image:width': '1200', 'image:height': '630'
  })) assert.ok(page.includes('property="og:' + name + '" content="' + value + '"'), name);
  assert.match(page, /property="og:title" content="ゾディアック暗号解読机 .*Zodiac Cipher Solver's Desk"/);
  assert.ok(fs.statSync(path.join(root, '.nojekyll')).isFile());
});

test('scripts parse, styles exist and the page runs from local files', () => {
  assert.match(page, /script-src 'self';/);
  assert.match(page, /connect-src 'none'/);
  assert.doesNotMatch(page, /\son(?:load|error|click|focus|input|change)\s*=/i);
  const scripts = page.match(/<script\b[^>]*>[\s\S]*?<\/script>/gi);
  const styles = page.match(/<link\b[^>]*rel="stylesheet"[^>]*>/gi);
  for (const tag of scripts) {
    assert.match(tag, /^<script\b[^>]*\bdefer\b[^>]*><\/script>$/);
    const [, file] = tag.match(/\bsrc="([\w-]+\.js)"/) || [];
    assert.ok(file, tag);
    new vm.Script(read(file), {filename: file});
  }
  for (const tag of styles) {
    const [, file] = tag.match(/\bhref="([\w-]+\.css)"/) || [];
    assert.ok(file, tag);
    assert.ok(read(file).length > 0, file);
  }
  for (const ext of ['js', 'css']) {
    for (const file of fs.readdirSync(root).filter(name => name.endsWith('.' + ext))) {
      assert.ok(page.includes('="' + file + '"'), file);
    }
  }
});

test('the footer opens the hub and the repository in separate tabs', () => {
  const footer = page.match(/<footer class="outbound">([\s\S]*?)<\/footer>/)[1];
  const links = footer.match(/<a\b[^>]+>/g);
  assert.equal(links.length, 2);
  for (const link of links) {
    assert.match(link, /target="_blank"/);
    assert.match(link, /rel="noopener noreferrer"/);
  }
  assert.ok(links[0].includes('href="https://hackinglab.online/"'));
  assert.ok(links[1].includes('href="https://github.com/ipusiron/' + slug + '"'));
});

test('the game and the desk record keep the existing storage namespace', () => {
  for (const file of ['table.js', 'record.js']) {
    assert.ok(read(file).includes('hlo.solverstable.preview.1'), file);
  }
});

test('the social image and both sets of screenshots have PNG headers and usable dimensions', () => {
  function size(file) {
    const bytes = fs.readFileSync(path.join(root, 'assets', file));
    assert.equal(bytes.toString('hex', 0, 8), '89504e470d0a1a0a', file);
    assert.equal(bytes.toString('ascii', 12, 16), 'IHDR', file);
    return [bytes.readUInt32BE(16), bytes.readUInt32BE(20)];
  }
  assert.deepEqual(size('screenshot.png'), [1200, 630]);
  for (const shot of ['cover', 'desk', 'case', 'mobile']) {
    for (const lang of ['ja', 'en']) {
      const [w, h] = size(lang + '/' + shot + '.png');
      if (shot === 'mobile') assert.ok(w >= 320 && w <= 430 && h > w);
      else assert.ok(w >= 1000 && h >= 600);
    }
  }
});
