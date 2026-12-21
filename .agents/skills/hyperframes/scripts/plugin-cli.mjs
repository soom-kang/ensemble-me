#!/usr/bin/env node
// Ensemble Me B-1 uses only a preinstalled global renderer.
import {spawnSync} from 'node:child_process';
import {readFileSync, realpathSync} from 'node:fs';
import {dirname, join, isAbsolute} from 'node:path';
import {homedir} from 'node:os';

const version = '0.10.58';
const env = {...process.env, HYPERFRAMES_NO_TELEMETRY: '1',
  HYPERFRAMES_NO_UPDATE_CHECK: '1', HYPERFRAMES_SKIP_SKILLS: '1'};
function globalBin(manager, args) {
  const result = spawnSync(manager, args, {encoding: 'utf8', env});
  const path = result.stdout?.trim();
  return result.status === 0 && path && isAbsolute(path) ? path : null;
}
function installed(bin) {
  if (!bin) return;
  try {
    const entry = realpathSync(join(bin, 'hyperframes'));
    const pkg = JSON.parse(readFileSync(join(dirname(entry), '..', 'package.json'), 'utf8'));
    if (pkg.name === 'hyperframes' && pkg.version === version) return entry;
  } catch {
    // The next global prefix may contain the pinned release.
  }
}
const args = process.argv.slice(2);
if (args[0] !== 'render') {
  console.error('Ensemble Me permits only local B-1 render through this launcher.');
  process.exit(2);
}
const bunBin = globalBin('bun', ['pm', 'bin', '-g']);
let entry = installed(bunBin) || installed(join(process.env.BUN_INSTALL || join(homedir(), '.bun'), 'bin'));
if (!entry) {
  const prefix = globalBin('npm', ['prefix', '-g']);
  entry = prefix && installed(join(prefix, 'bin'));
}
if (!entry) {
  console.error('Use Remotion. Before production, install hyperframes@' + version + ' globally with Bun or npm.');
  process.exit(1);
}
const result = spawnSync(process.execPath, [entry, ...args], {env, stdio: 'inherit'});
if (result.error) console.error(result.error.message);
process.exitCode = result.status ?? 1;
