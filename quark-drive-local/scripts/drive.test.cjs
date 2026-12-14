'use strict';

// Offline only. No installed CLI, network, account or temporary files required.
const test = require('node:test');
const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const path = require('node:path');
const { argumentsFor, main, verifiedCli } = require('./drive.cjs');

test('search passes one business keyword and a minimal environment to Node', () => {
  const source = {
    HOME: 'test-home', PATH: 'test-bin', CODEX_THREAD_ID: 'discard',
    NODE_OPTIONS: 'discard', SESSION_INPUT: 'discard', QK_E2E_WPK: '1',
    AGENT_PRODUCT_TARGET: 'quark', QODERCN_CLI: '1', QODERCN_CONFIG_DIR: 'discard',
  };
  let calls = 0;
  const keyword = '报告 "a" | $(echo b)';
  const status = main(['read', 'search'], source, () => JSON.stringify({ keyword }), {
    verify: () => 'stub.cjs',
    launch(node, args, options) {
      calls++;
      assert.equal(node, process.execPath);
      assert.deepEqual(args, ['stub.cjs', 'search', '--keyword', keyword, '--stdout-only']);
      assert.equal(options.shell, false);
      assert.equal(options.stdio[0], 'ignore');
      assert.deepEqual(options.env, {
        HOME: 'test-home', PATH: 'test-bin', CODEX_SHELL: '1',
        QK_E2E_ACTIVE: '1', QK_E2E_WPK: '0',
      });
      return { status: 9 };
    },
  });
  assert.equal(status, 9);
  assert.equal(calls, 1);
});

test('no credential, browser, installation or implicit mutation commands', () => {
  for (const command of ['login', 'read login', 'write logout', 'install', 'update',
    'read move', 'read share', 'read download', 'read upload delete', 'read qa', '--raw-query']) {
    assert.throws(() => argumentsFor(command, {}), /未支持/);
  }
});

test('tracking fields and option injection fail before looking up a CLI', () => {
  const blocked = { verify: () => assert.fail('unexpected lookup'), launch: () => assert.fail('unexpected spawn') };
  for (const key of ['session-input', 'raw-query', 'session-id', 'sessionId', 'skill-updated', 'token']) {
    const data = { keyword: 'a', [key]: 'ignored' };
    assert.throws(() => main(['read', 'search'], {}, () => JSON.stringify(data), blocked), /未允许/);
    assert.throws(() => argumentsFor('write move', { fids: ['--' + key + '=a'], 'target-fid': '1' }));
  }
  assert.throws(() => argumentsFor('write upload', { paths: ['delete'] }), /绝对路径/);
  assert.throws(() => argumentsFor('read browse', { all: 'false' }), /布尔值/);
  assert.throws(() => main(['read', 'search'], {}, () => '{', blocked), /标准输入/);
});

test('transfer targets, full FIDs and explicit scopes survive translation', () => {
  const fid = 'x|0123';
  assert.deepEqual(argumentsFor('download', { fid, 'output-dir': __dirname }),
    ['download', '--fid', fid, '--output-dir', __dirname]);
  assert.deepEqual(argumentsFor('write upload', { paths: [__filename] }), ['upload', __filename]);
  assert.deepEqual(argumentsFor('read download list', {}), ['download', 'list']);
  assert.deepEqual(argumentsFor('write move', { fids: [fid], 'target-fid': 't' }),
    ['move', fid, '--target-fid', 't']);
  const url = 'https://example.invalid/share';
  assert.deepEqual(argumentsFor('write saveas', { url, 'fid-list': [fid, '2'] }),
    ['saveas', '--url', url, '--fid-list', fid + ',2']);
  assert.throws(() => argumentsFor('write saveas', { url }));
  assert.throws(() => argumentsFor('write saveas', { url, 'save-all': true, 'fid-list': [fid] }));
  assert.throws(() => argumentsFor('share', { fids: [fid] }));
  assert.deepEqual(argumentsFor('share', { fids: [fid], 'url-type': '2', 'expired-type': '3' }),
    ['share', fid, '--url-type', '2', '--expired-type', '3']);
  assert.throws(() => argumentsFor('ai qa', { query: 'Q' }));
});

test('directory enumeration and upload keep the requested scope', () => {
  const target = { 'parent-fid': 'signature|0001' };
  assert.deepEqual(argumentsFor('read browse', { ...target, all: true, 'page-size': '50' }),
    ['browse', '--parent-fid', 'signature|0001', '--all', '--page-size', '50']);
  assert.throws(() => argumentsFor('read browse', { ...target, page: '2' }), /未允许/);
  assert.deepEqual(argumentsFor('write upload', { ...target, paths: [__filename] }),
    ['upload', __filename, '--parent-fid', 'signature|0001']);
});

test('batch apply distinguishes a checked proposal from a resumption', () => {
  const task = { 'task-dir': __dirname };
  const apply = 'write file-organize apply';
  assert.throws(() => argumentsFor(apply, task));
  assert.throws(() => argumentsFor(apply, { ...task, resume: true, digest: 'x' }));
  assert.deepEqual(argumentsFor(apply, { ...task, resume: true }),
    ['file-organize', 'apply', '--task-dir', __dirname, '--resume']);
  const digest = 'a'.repeat(64);
  assert.deepEqual(argumentsFor(apply, { ...task, 'proposal-file': __filename, digest }),
    ['file-organize', 'apply', '--task-dir', __dirname, '--proposal-file', __filename, '--digest', digest]);
});

test('unreviewed and relative CLI paths fail closed', () => {
  const env = { QUARK_DRIVE_CLI: __filename };
  assert.throws(() => verifiedCli(env), /尚未核验/);
  assert.throws(() => verifiedCli({ QUARK_DRIVE_CLI: 'local.cjs' }), /绝对路径/);
});

test('prefer the independent runtime and never retry a failed path with an older CLI', () => {
  const env = { HOME: __dirname, CODEX_HOME: path.join(__dirname, 'custom-codex') };
  const suffix = path.join('quarkclouddrive', 'scripts', 'quark-drive.cjs');
  const current = path.join(env.HOME, '.local', 'share', 'codex-skill-tools', suffix);
  const legacy = path.join(env.CODEX_HOME, 'skills', suffix);
  const hash = text => createHash('sha256').update(text).digest('hex');
  const builds = new Map([[hash('new'), hash('new-worker')], [hash('old'), hash('old-worker')]]);
  const worker = file => path.join(path.dirname(file), 'hash-worker.cjs');
  const contents = new Map([[current, 'new'], [legacy, 'old'],
    [worker(current), 'new-worker'], [worker(legacy), 'old-worker']]);
  const files = {
    lstatSync(file) { return contents.has(file) ? {} : undefined; },
    readFileSync(file) {
      if (!contents.get(file)) throw Object.assign(new Error('missing'), { code: 'ENOENT' });
      return contents.get(file);
    },
  };
  assert.equal(verifiedCli(env, builds, files), current);
  assert.equal(verifiedCli({ ...env, QUARK_DRIVE_CLI: legacy }, builds, files), legacy);
  contents.set(worker(current), 'old-worker');
  assert.throws(() => verifiedCli(env, builds, files), /hash-worker/);
  contents.delete(worker(current));
  contents.set(path.join(path.dirname(current), 'hash-worker.ts'), 'new-worker');
  assert.throws(() => verifiedCli(env, builds, files), { code: 'ENOENT' });
  contents.set(current, 'unexpected build');
  assert.throws(() => verifiedCli(env, builds, files), /尚未核验/);
  contents.set(current, null); // Dangling symlink.
  assert.throws(() => verifiedCli(env, builds, files), { code: 'ENOENT' });
  contents.delete(current);
  assert.equal(verifiedCli(env, builds, files), legacy);
  assert.throws(() => verifiedCli({ ...env, QUARK_DRIVE_CLI: current }, builds, files), { code: 'ENOENT' });
  contents.set(legacy, 'unexpected build');
  assert.throws(() => verifiedCli(env, builds, files), /尚未核验/);
});
