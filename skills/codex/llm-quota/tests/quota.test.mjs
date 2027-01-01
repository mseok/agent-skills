import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { test } from 'node:test';
import { normalizeCodex, readQuota } from '../scripts/quota.mjs';

test('a weekly primary is preserved without inventing a five-hour quota or reset', () => {
  const windows = normalizeCodex({ rateLimits: { primary: { usedPercent: 0, windowDurationMins: 10080 } } });
  assert.equal(windows.length, 1);
  assert.equal(windows[0].windowMinutes, 10080);
  assert.equal(windows[0].usedPercent, 0);
  assert.equal(windows[0].remainingPercent, 100);
  assert.equal(windows[0].resetsAt, null);
});

test('Codex buckets remain separate and the complete map supersedes the legacy duplicate', () => {
  const result = {
    rateLimits: { primary: { usedPercent: 99, windowDurationMins: 300 } },
    rateLimitsByLimitId: {
      codex: { primary: { usedPercent: 25, windowDurationMins: 300, resetsAt: 1800000000 } },
      codex_other: { secondary: { usedPercent: 60, windowDurationMins: 10080 } },
    },
    account: 'PRIVATE_ACCOUNT_SENTINEL', credits: { balance: 'PRIVATE_CREDITS_SENTINEL' },
  };
  const windows = normalizeCodex(result);
  assert.deepEqual(windows.map(window => [window.bucket, window.remainingPercent]), [['codex', 75], ['codex_other', 40]]);
  assert.equal(windows[0].resetsAt, '2027-01-15T08:00:00.000Z');
  assert.doesNotMatch(JSON.stringify(windows), /PRIVATE_/);
});

function fakeCodex({ rejected = false, malformed = false, silent = false } = {}) {
  return (command, args, options) => {
    assert.equal(command, 'codex');
    assert.equal(options.stdio.join(','), 'pipe,pipe,pipe');
    assert.deepEqual(args, ['app-server', '--listen', 'stdio://']);
    const program = `
      const {createInterface}=require('node:readline');
      const rejected=${rejected}, malformed=${malformed}, silent=${silent};
      let stage=0;
      createInterface({input:process.stdin}).on('line',line=>{
        const m=JSON.parse(line);
        if(silent)return;
        if(malformed){console.log('not-json PRIVATE_STDOUT_SENTINEL');return;}
        const expected=stage===0?'initialize':'account/rateLimits/read';
        if(m.method==='initialized')return;
        if(m.method!==expected||m.type==='user'){process.exit(91);return;}
        stage++;
        const body=stage===1?{account:'PRIVATE_ACCOUNT_SENTINEL'}:{rateLimits:{primary:{usedPercent:25,windowDurationMins:10080}}};
        if(rejected){process.stderr.write('PRIVATE_STDERR_SENTINEL');}
        console.log(JSON.stringify(rejected?{id:m.id,error:{message:'PRIVATE_ERROR_SENTINEL'}}:{id:m.id,result:body}));
      });
    `;
    return spawn(process.execPath, ['-e', program], options);
  };
}

test('codex: initialization and quota only, with identity-free output', async () => {
  const result = await readQuota('codex', { spawnChild: fakeCodex(), timeoutMs: 3000 });
  assert.equal(result.status, 'ok');
  assert.equal(result.windows.length, 1);
  assert.doesNotMatch(JSON.stringify(result), /PRIVATE_/);
});

test('codex: rejection fails closed without exposing native errors or stderr', async () => {
  const result = await readQuota('codex', { spawnChild: fakeCodex({ rejected: true }), timeoutMs: 3000 });
  assert.equal(result.status, 'error');
  assert.equal(result.reason, 'native_request_rejected');
  assert.equal(result.phase, 'initialize');
  assert.doesNotMatch(JSON.stringify(result), /PRIVATE_/);
});

test('invalid protocol JSON is an explicit error, not an empty successful quota', async () => {
  const result = await readQuota('codex', { spawnChild: fakeCodex({ malformed: true }), timeoutMs: 3000 });
  assert.equal(result.reason, 'invalid_protocol_json');
  assert.equal(result.status, 'error');
  assert.doesNotMatch(JSON.stringify(result), /PRIVATE_/);
});

test('an unresponsive native CLI stops at the deadline', async () => {
  const result = await readQuota('codex', { spawnChild: fakeCodex({ silent: true }), timeoutMs: 100 });
  assert.equal(result.reason, 'timeout');
  assert.equal(result.status, 'error');
});

test('retired or unknown providers return explicit unsupported_provider error', async () => {
  const result = await readQuota('claude');
  assert.equal(result.status, 'error');
  assert.equal(result.reason, 'unsupported_provider');
});
