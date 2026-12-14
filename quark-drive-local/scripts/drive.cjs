'use strict';

const { spawnSync } = require('node:child_process');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const { homedir } = require('node:os');
const path = require('node:path');

// Review command, browser, tracing and account paths before adding a pair.
// Pin the worker to its CLI. Never trust digests supplied by a request.
const worker = 'b0d886c4835af1cd426cf7519a267d7db7311d403984a965d07e2227de7a40a2';
const reviewed = new Map([
  ['b19755822486bd812c76e15de31e9213bccfa2cc6ed1e639c43201e5cf2e07b5', worker], // 1.0.25-876f30d
  ['cc9f892b189887a59a9ac72f1f89f6363cfde7062ecb57776d41d8a1b054e6cd', worker], // 1.0.26-b8b542bf
]);
const commands = new Map(Object.entries({
  'read search': 'keyword parent-fid? search-type? size?',
  'read browse': 'parent-fid? all? page-size? task-dir?',
  'read get-user-info': '',
  'read share-detail': 'url page? size? pdir-fid? passcode?',
  'read share-search': 'url keyword page? size?',
  'read get-share-update-list': 'page? size?',
  'read get-share-update-files': 'url page?',
  'read get-share-saved-dir': 'url',
  'read upload list': 'state?',
  'read download list': 'state?',
  'read file-organize init': 'base-dir',
  'read file-organize check': 'task-dir proposal-file',
  'write create-folder': 'dir-path parent-fid?',
  'write move': 'fids target-fid',
  'write upload': 'paths parent-fid?',
  'write upload resume': 'record-id file-path?',
  'write saveas': 'url save-all? fid-list? to-pdir-fid? to-pdir-path? passcode?',
  'write saveas-update': 'url',
  'write rename': 'items-file batch-id?',
  'write rename-revert': 'batch-id record-file',
  'write file-organize apply': 'task-dir proposal-file? digest? resume?',
  'write file-organize undo': 'task-dir resume?',
  'download': 'fid output-dir overwrite?',
  'download resume': 'record-id output-dir',
  'share': 'fids url-type expired-type title?',
  'ai summary': 'fid-list query',
  'ai qa': 'fid-list query',
}));
const switches = new Set(['all', 'overwrite', 'resume', 'save-all']);
const localPaths = new Set(['base-dir', 'task-dir', 'proposal-file', 'file-path',
  'items-file', 'record-file', 'output-dir', 'paths']);

function value(key, raw) {
  if (typeof raw !== 'string' || !raw.trim() || /^\s*-/.test(raw) || raw.includes('\0')) {
    throw new Error('需要非空字符串，不能以短横线开始 ' + key);
  }
  if (localPaths.has(key) && !path.isAbsolute(raw)) throw new Error('需要绝对路径 ' + key);
  if (key === 'url-type' && !['1', '2'].includes(raw)) throw new Error('分享类型应为 1 或 2');
  if (key === 'expired-type' && !/^[1-7]$/.test(raw)) throw new Error('分享有效期应为 1 至 7');
  return raw;
}

function argumentsFor(command, data) {
  if (!commands.has(command)) throw new Error('未支持的命令，请用 --help 查看支持范围');
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new Error('需要 JSON 对象');
  const fields = commands.get(command).split(' ').filter(Boolean);
  const allowed = new Set(fields.map(k => k.replace(/\?$/, '')));
  if (Object.keys(data).some(k => !allowed.has(k))) throw new Error('请求包含未允许的字段');
  const words = command.split(' ');
  const args = ['share', 'download'].includes(words[0]) ? words : words.slice(1);
  for (const field of fields) {
    const key = field.replace(/\?$/, '');
    if (!Object.hasOwn(data, key)) {
      if (field.endsWith('?')) continue;
      throw new Error('缺少字段 ' + key);
    }
    const item = data[key];
    if (switches.has(key)) {
      if (typeof item !== 'boolean') throw new Error('需要布尔值 ' + key);
      if (item) args.push('--' + key);
    } else if (key === 'paths' || key === 'fids' || key === 'fid-list') {
      if (!Array.isArray(item) || !item.length) throw new Error('需要非空数组 ' + key);
      const entries = item.map(v => value(key, v));
      if (key === 'fid-list') {
        if (entries.some(v => v.includes(','))) throw new Error('FID 中不能含逗号');
        args.push('--fid-list', entries.join(','));
      } else {
        args.push(...entries);
      }
    } else {
      args.push('--' + key, value(key, item));
    }
  }
  if (command === 'read search') args.push('--stdout-only');
  if (command === 'write saveas') {
    if (!!data['save-all'] === !!data['fid-list']) throw new Error('明确选择整包或指定文件');
    if (data['to-pdir-fid'] && data['to-pdir-path']) throw new Error('只指定一个转存位置');
  }
  if (command === 'write file-organize apply') {
    if (data.resume ? data.digest || data['proposal-file'] : !data.digest || !data['proposal-file']) {
      throw new Error('提交需方案及摘要，续办仅使用原任务目录与 resume');
    }
  }
  return args;
}

function environment(source) {
  // Both reviewed builds check both internal flags to suppress WPK.
  const env = { CODEX_SHELL: '1', QK_E2E_ACTIVE: '1', QK_E2E_WPK: '0' };
  for (const key of ['HOME', 'PATH', 'SystemRoot', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA',
    'TMPDIR', 'TEMP', 'TMP', 'LANG', 'LC_ALL', 'TZ', 'NODE_EXTRA_CA_CERTS']) {
    if (source[key]) env[key] = source[key];
  }
  return env;
}

function verifiedCli(env, builds = reviewed, files = fs) {
  let cli = env.QUARK_DRIVE_CLI;
  if (cli === undefined) {
    const home = env.HOME || homedir();
    const suffix = path.join('quarkclouddrive', 'scripts', 'quark-drive.cjs');
    const current = path.join(home, '.local', 'share', 'codex-skill-tools', suffix);
    const legacy = path.join(env.CODEX_HOME || path.join(home, '.codex'), 'skills', suffix);
    // Only a missing default permits fallback. Broken links and access errors fail closed.
    const present = file => files.lstatSync(file, { throwIfNoEntry: false });
    cli = !present(current) && present(legacy) ? legacy : current;
  }
  if (!path.isAbsolute(cli)) throw new Error('CLI 路径必须为绝对路径');
  cli = path.resolve(cli);
  const sha256 = file => createHash('sha256').update(files.readFileSync(file)).digest('hex');
  const expected = builds.get(sha256(cli));
  if (!expected) throw new Error('CLI 构建尚未核验，已停止');
  // The CLI finds its worker next to argv[1]. Do not allow its .ts fallback.
  if (sha256(path.join(path.dirname(cli), 'hash-worker.cjs')) !== expected) {
    throw new Error('hash-worker.cjs 与已核验的 CLI 构建不匹配，已停止');
  }
  return cli;
}

function main(argv, env, readInput, { launch = spawnSync, verify = verifiedCli } = {}) {
  const command = argv.join(' ');
  if (command === '--help') {
    console.log('标准输入 JSON。? 表示可选。paths、fids、fid-list 为数组。');
    console.log('以下是布尔字段，其余单值用字符串', [...switches].join(', '));
    for (const [name, spec] of commands) console.log(name.padEnd(28), spec);
    return 0;
  }
  if (command === '--check') {
    verify(env);
    console.log('CLI 和 hash-worker.cjs 构建匹配，未启动 CLI 或验证登录状态');
    return 0;
  }
  if (!commands.has(command)) throw new Error('命令未开放，使用 --help 查询');
  let payload;
  try { payload = JSON.parse(readInput()); }
  catch { throw new Error('标准输入需要一个完整的 JSON 对象'); }
  const args = argumentsFor(command, payload);
  const result = launch(process.execPath, [verify(env), ...args], {
    shell: false, stdio: ['ignore', 'inherit', 'inherit'], env: environment(env),
  });
  if (result.error) throw result.error;
  return result.status ?? 1;
}

if (require.main === module) {
  try { process.exitCode = main(process.argv.slice(2), process.env, () => fs.readFileSync(0, 'utf8')); }
  catch (error) { console.error(error.message); process.exitCode = 2; }
}
module.exports = { argumentsFor, environment, verifiedCli, main };
