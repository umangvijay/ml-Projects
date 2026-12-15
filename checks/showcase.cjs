// Local contract checks for the Pages examples. No network requests.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const page = fs.readFileSync('showcase/index.html', 'utf8');
for (const [, link] of page.matchAll(/href="([^"]+)"/g)) {
  if (link.startsWith('#')) assert.ok(page.includes('id="' + link.slice(1) + '"'), link);
  else if (/^[a-z-]+\/$/.test(link)) assert.ok(fs.existsSync('showcase/' + link + 'index.html'), link);
}
const code = page.match(/function rankMetrics[\s\S]*?\n\}/)[0];
const rank = vm.runInNewContext(code + '\nrankMetrics', {}, {timeout: 500});
assert.equal(rank(['Guide','Guide','Notes'], 2).recall, 0.5);
assert.equal(rank(['Other','Notes','Guide'], 3).rr, 0.5);
assert.equal(rank(['Other','Notes','Guide'], 1).rr, 0);
assert.equal(rank(['Guide','Notes','Guide'], 3).recall, 1);
console.log('Ranking, anchors and demo links passed.');
