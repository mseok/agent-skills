#!/usr/bin/env node
import { spawn } from 'node:child_process';
import { realpathSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { pathToFileURL } from 'node:url';
import { readGeminiQuota } from './gemini-acp.mjs';

const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const percentage = value => typeof value === 'number' && Number.isFinite(value) && value >= 0 ? value : null;

function resetTime(value) {
  if (typeof value !== 'number' && typeof value !== 'string') return null;
  const date = new Date(typeof value === 'number' ? value * 1000 : value);
  return Number.isNaN(date.getTime()) ? null : date.toISOString();
}

function windowValue({ id, bucket, scope, minutes, used, reset }) {
  const usedPercent = percentage(used);
  return {
    id, bucket, scope,
    windowMinutes: typeof minutes === 'number' && Number.isFinite(minutes) && minutes > 0 ? minutes : null,
    usedPercent,
    remainingPercent: usedPercent === null ? null : Math.max(0, 100 - usedPercent),
    resetsAt: resetTime(reset),
  };
}

export function normalizeCodex(result) {
  if (!object(result)) return [];
  const buckets = object(result.rateLimitsByLimitId) && Object.keys(result.rateLimitsByLimitId).length
    ? Object.entries(result.rateLimitsByLimitId)
    : object(result.rateLimits) ? [[result.rateLimits.limitId ?? 'codex', result.rateLimits]] : [];
  return buckets.flatMap(([bucket, snapshot]) => {
    if (!object(snapshot)) return [];
    return ['primary', 'secondary'].flatMap(slot => {
      const raw = snapshot[slot];
      return object(raw) ? [windowValue({
        id: slot, bucket, scope: 'account', minutes: raw.windowDurationMins,
        used: raw.usedPercent, reset: raw.resetsAt,
      })] : [];
    });
  });
}

export function readQuota(provider, { spawnChild = spawn, timeoutMs = 25_000, gemini = {} } = {}) {
  if (provider === 'gemini') return readGeminiQuota({ spawnChild, timeoutMs, ...gemini });
  if (provider !== 'codex') {
    return Promise.resolve({
      provider,
      source: 'unknown',
      checkedAt: new Date().toISOString(),
      status: 'error',
      reason: 'unsupported_provider',
      windows: [],
    });
  }
  return new Promise(resolve => {
    const child = spawnChild('codex', ['app-server', '--listen', 'stdio://'], {
      stdio: ['pipe', 'pipe', 'pipe'],
      env: process.env,
    });
    const lines = createInterface({ input: child.stdout });
    let settled = false;
    let phase = 'initialize';
    const timer = setTimeout(() => finish({ status: 'error', reason: 'timeout', phase }), timeoutMs);

    function finish(result) {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      lines.close();
      child.stdin.end();
      child.kill('SIGTERM');
      const killTimer = setTimeout(() => child.kill('SIGKILL'), 1000);
      killTimer.unref();
      child.once('close', () => clearTimeout(killTimer));
      resolve({
        provider: 'codex',
        source: 'native CLI: account/rateLimits/read',
        checkedAt: new Date().toISOString(),
        windows: [],
        ...result,
      });
    }

    const send = message => child.stdin.write(`${JSON.stringify(message)}\n`);
    function requestUsage() {
      phase = 'quota';
      send({ method: 'initialized' });
      send({ id: 2, method: 'account/rateLimits/read' });
    }

    child.stderr.resume();
    child.on('error', error => finish({ status: 'error', reason: error.code === 'ENOENT' ? 'cli_missing' : 'spawn_failed', phase }));
    child.stdin.on('error', () => finish({ status: 'error', reason: 'cli_input_closed', phase }));
    child.on('close', () => finish({ status: 'error', reason: 'cli_exited_before_response', phase }));
    lines.on('line', line => {
      if (settled || !line.trim()) return;
      let message;
      try { message = JSON.parse(line); }
      catch { finish({ status: 'error', reason: 'invalid_protocol_json', phase }); return; }
      if (!object(message)) {
        finish({ status: 'error', reason: 'invalid_protocol_message', phase });
        return;
      }
      if ('id' in message && 'method' in message) {
        finish({ status: 'error', reason: 'interaction_required', phase });
        return;
      }
      const expected = phase === 'initialize' ? 1 : 2;
      if (message.id !== expected) return;
      if (message.error) {
        finish({ status: 'error', reason: 'native_request_rejected', phase });
        return;
      }
      if (phase === 'initialize') { requestUsage(); return; }
      if (!object(message.result)) { finish({ status: 'error', reason: 'invalid_quota_response', phase }); return; }
      const windows = normalizeCodex(message.result);
      finish({ status: windows.some(window => window.usedPercent !== null) ? 'ok' : 'unavailable', windows });
    });

    send({
      id: 1,
      method: 'initialize',
      params: { clientInfo: { name: 'llm_quota_skill', version: '1.1.0' }, capabilities: { experimentalApi: true } },
    });
  });
}

async function main() {
  const [target = 'all', ...extra] = process.argv.slice(2);
  if (target === '--help' && !extra.length) {
    console.log('Usage: node quota.mjs [codex|gemini|all]\nRead live native subscription quotas without model inference (all checks active CLI providers: codex).');
    return;
  }
  if (!['codex', 'gemini', 'all'].includes(target) || extra.length) {
    console.log(JSON.stringify({ status: 'error', reason: 'usage: quota.mjs [codex|gemini|all]' }));
    process.exitCode = 2;
    return;
  }
  const activeProviders = target === 'all' ? ['codex'] : [target];
  const providers = await Promise.all(activeProviders.map(provider => readQuota(provider)));
  console.log(JSON.stringify({ schemaVersion: 1, accountScope: 'calling environment native CLI login', providers }, null, 2));
  if (providers.some(result => result.status === 'error')) process.exitCode = 1;
}

if (process.argv[1] && pathToFileURL(realpathSync(process.argv[1])).href === import.meta.url) await main();
