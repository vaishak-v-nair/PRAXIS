import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { uvAsset, downloadVerified, ensureUv, runCommand, sha256, managedDirectory, windowsPowerShell, windowsPowerShellEnv } from '../src/lib/review-runtime.js';

function temporary(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'praxis-runtime-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  return root;
}

test('every supported uv runtime uses a vendor URL and an exact SHA256 pin', () => {
  for (const platform of ['win32', 'darwin', 'linux']) for (const arch of ['x64', 'arm64']) {
    const asset = uvAsset(platform, arch);
    assert.match(asset.url, /^https:\/\/github.com\/astral-sh\/uv\/releases\/download\/0\.12\.22\//);
    assert.match(asset.sha256, /^[0-9a-f]{64}$/);
  }
  assert.throws(() => uvAsset('freebsd', 'x64'), /does not support/);
});

test('a corrupt, oversized or failed download is never saved as a usable runtime', async t => {
  const root = temporary(t), target = path.join(root, 'runtime.zip');
  const asset = { url: uvAsset().url, sha256: sha256('expected') };
  await assert.rejects(downloadVerified(asset, target, { fetchImpl: async () => new Response('corrupt') }), /checksum mismatch/);
  await assert.rejects(downloadVerified(asset, target, { maxBytes: 3, fetchImpl: async () => new Response('large') }), /size limit/);
  await assert.rejects(downloadVerified(asset, target, { fetchImpl: async () => new Response('', { status: 403 }) }), /HTTP 403/);
  assert.equal(fs.existsSync(target), false);
  await downloadVerified(asset, target, { fetchImpl: async () => new Response('expected') });
  assert.equal(fs.readFileSync(target, 'utf8'), 'expected');
});

test('runtime checksum failure prevents archive extraction and tool execution', async t => {
  const root = temporary(t); let ran = false;
  await assert.rejects(ensureUv(root, { fetchImpl: async () => new Response('corrupt'), run: async () => { ran = true; } }), /checksum mismatch/);
  assert.equal(ran, false);
});

test('runtime directories cannot escape managed home through a traversal or symbolic link', t => {
  const root = temporary(t), home = path.join(root, 'home'), outside = path.join(root, 'outside');
  fs.mkdirSync(home); fs.mkdirSync(outside);
  assert.throws(() => managedDirectory(outside, home), /escaped/);
  fs.symlinkSync(outside, path.join(home, 'tools'), process.platform === 'win32' ? 'junction' : 'dir');
  assert.throws(() => managedDirectory(path.join(home, 'tools/uv'), home), /symbolic links/);
  assert.deepEqual(fs.readdirSync(outside), []);
});

test('setup command errors and timeouts propagate instead of becoming successful setup', async () => {
  await assert.rejects(runCommand(process.execPath, ['-e', 'process.exit(7)']), /code 7/);
  await assert.rejects(runCommand(process.execPath, ['-e', 'setInterval(()=>{},1000)'], { timeout: 150 }), /time limit/);
  const controller = new AbortController(); controller.abort();
  await assert.rejects(runCommand(process.execPath, ['-e', 'process.exit(0)'], { signal: controller.signal }));
});

test('Windows archive extraction remains available without PowerShell on PATH', { skip: process.platform !== 'win32' }, async t => {
  const root = temporary(t), archive = path.join(root, 'small runtime.zip'), extracted = path.join(root, 'extracted');
  fs.writeFileSync(path.join(root, 'runtime.txt'), 'checked runtime');
  const quote = text => "'" + text.replaceAll("'", "''") + "'";
  const env = windowsPowerShellEnv({ ...process.env, PATH: path.dirname(process.execPath) });
  await runCommand(windowsPowerShell(), ['-NoProfile', '-NonInteractive', '-Command',
    `$ErrorActionPreference = 'Stop'; Compress-Archive -LiteralPath ${quote(path.join(root, 'runtime.txt'))} -DestinationPath ${quote(archive)}; Expand-Archive -LiteralPath ${quote(archive)} -DestinationPath ${quote(extracted)}`], { env, timeout: 30000 });
  assert.equal(fs.readFileSync(path.join(extracted, 'runtime.txt'), 'utf8'), 'checked runtime');
});

test('Windows extraction excludes inherited incompatible modules and preserves other environment settings', () => {
  const input = { SystemRoot: 'C:\\Windows', PSModulePath: 'foreign-sdk-modules', PSMODULEPATH: 'another-foreign-module', PATH: 'node-directory' };
  const env = windowsPowerShellEnv(input);
  assert.deepEqual(Object.keys(env).filter(key => key.toLowerCase() === 'psmodulepath'), ['PSModulePath']);
  assert.equal(env.PSModulePath, 'C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules');
  assert.equal(env.PATH, 'node-directory');
  assert.equal(input.PSModulePath, 'foreign-sdk-modules', 'The caller environment is not mutated');
});
