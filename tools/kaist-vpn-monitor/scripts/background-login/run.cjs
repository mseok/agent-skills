#!/usr/bin/env node
'use strict';
// No credentials, OTPs, session URLs, page snapshots or browser logs are emitted.
delete process.env.DEBUG;
delete process.env.PWDEBUG;
const fs = require('node:fs/promises');
const net = require('node:net');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const {execFile, spawn} = require('node:child_process');
const {promisify} = require('node:util');
const {randomUUID} = require('node:crypto');
const run = promisify(execFile);
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
const {loadSettings} = require('./settings.cjs');
const {ORIGIN, OTP_ORIGIN, originIs, allowedRequest, allowedLauncher, emailFrame, portalReady} = require('./browser-policy.cjs');
const {startVpnProxy} = require('./vpn-proxy.cjs');
const scriptRoot = path.resolve(__dirname, '..');
const runtime = path.join(os.homedir(), 'Library', 'Caches', 'kaist-vpn-monitor');
const healthCheckOnly = process.argv.includes('--health-check');
const emit = result => process.stdout.write(JSON.stringify(result) + '\n');
let stage = 'prerequisites', attempts = 0, context, proxy, lock;
function stop(reason) {const error = new Error(reason);error.safeReason = reason;throw error;}
async function helper(name) {
  const bundled = path.resolve(scriptRoot, '..', 'bin', name);
  if (await fs.stat(bundled).catch(() => null)) return bundled;
  const source = path.join(scriptRoot, name + '.swift');
  const binary = path.join(runtime, name);
  const src = await fs.stat(source);
  const compiled = await fs.stat(binary).catch(() => null);
  if (!compiled || compiled.mtimeMs < src.mtimeMs) await run('/usr/bin/swiftc', [source, '-o', binary], {timeout:60000});
  return binary;
}
async function removePrivatePath(target) {
  try {await fs.unlink(target);}
  catch (error) {if (error.code !== 'ENOENT') throw error;}
}
async function waitConnectorOtp(scope) {
  const socketPath = path.join(runtime, 'connector-otp.sock');
  const requestPath = path.join(runtime, 'connector-otp-request.json');
  const expiresAtMs = Date.now() + 90000;
  const requestId = randomUUID();
  await removePrivatePath(socketPath);
  await removePrivatePath(requestPath);
  let server;
  try {
    return await new Promise((resolve, reject) => {
      let settled = false, timer;
      const finish = (error, code) => {
        if (settled) return;
        settled = true;
        if (timer) clearTimeout(timer);
        if (server?.listening) server.close(() => {});
        error ? reject(error) : resolve(code);
      };
      server = net.createServer(client => {
        let input = '', handled = false;
        client.setEncoding('utf8');
        client.setTimeout(2000,()=>client.destroy());
        client.on('error', () => {});
        client.on('data', chunk => {
          if (handled) return;
          input += chunk;
          if (input.length > 256) {handled = true;client.end('rejected\n');return;}
          const newline = input.indexOf('\n');
          if (newline < 0) return;
          handled = true;
          let message;
          try {message=JSON.parse(input.slice(0,newline));} catch {client.end('rejected\n');return;}
          if(!message||message.requestId!==requestId||Date.now()>=expiresAtMs){client.end('rejected\n');return;}
          const code = message.code;
          if (code === 'abort') {
            client.end('aborted\n');
            const error = new Error('connector_email_unavailable');
            error.safeReason = 'connector_email_unavailable';
            finish(error);
            return;
          }
          if (typeof code!=='string'||!/^\d{6}$/.test(code) || input.slice(newline + 1).trim()) {client.end('rejected\n');return;}
          client.end('accepted\n');
          finish(null,code);
        });
      });
      server.once('error', error => finish(error));
      server.listen(socketPath, async () => {
        try {
          await fs.chmod(socketPath,0o600);
          await fs.writeFile(requestPath,JSON.stringify({requestId,capturedAtMs:scope.capturedAtMs,expiresAtMs,otpSender:scope.otpSender}),{mode:0o600});
          await fs.chmod(requestPath,0o600);
          timer = setTimeout(() => {
            const error = new Error('connector_email_timeout');
            error.safeReason = 'connector_email_timeout';
            finish(error);
          },90000);
        } catch (error) {finish(error);}
      });
    });
  } finally {
    if (server?.listening) await new Promise(resolve => server.close(() => resolve()));
    await removePrivatePath(socketPath);
    await removePrivatePath(requestPath);
  }
}
// SMS OTP fallback (added 2026-11-06 after KVPN stopped delivering OTP mail). The user's phone
// forwards only the six-digit KVPN SMS code and its receive time to this host over Tailscale.
// The listener exists only during one OTP wait (150 s), accepts only the configured phone address,
// ignores codes received before the SMS was requested, and never logs or stores a code.
// BEGIN openSmsOtp
function openSmsOtp(config, requestedAtMs, timeoutMs = 90000) {
  const failure = reason => {const error = new Error(reason);error.safeReason = reason;return error;};
  let server, timer, finish, settled = false, seen = '';
  const code = new Promise((resolve, reject) => {
    finish = (error, value) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      server.close(() => {});
      server.closeAllConnections();
      error ? reject(error) : resolve(value);
    };
  });
  code.catch(() => {});
  server = http.createServer((request, response) => {
    const reply = status => {response.writeHead(status, {'Content-Type':'text/plain', Connection:'close'});response.end();};
    if (String(request.socket.remoteAddress).replace(/^::ffff:/, '') !== config.phone) {reply(403);return;}
    if (request.method !== 'POST' || request.url !== '/kvpn-otp') {reply(404);return;}
    let body = '';
    request.setEncoding('utf8');
    request.on('data', chunk => {
      body += chunk;
      if (body.length > 1024) {reply(413);request.destroy();}
    });
    request.on('end', () => {
      if (body.length > 1024) return;
      let value;
      try {value = JSON.parse(body);} catch {value = null;}
      const received = value?.receivedStamp;
      if (typeof value?.code !== 'string' || !/^\d{6}$/.test(value.code) || !Number.isSafeInteger(received)) {
        seen = 'sms_otp_malformed';reply(400);return;
      }
      // Accept so the phone stops retrying; a code received before this request is stale.
      reply(200);
      if (received < requestedAtMs - 20000 || received > Date.now() + 20000) {seen = 'sms_otp_stale';return;}
      finish(null, value.code);
    });
  });
  server.headersTimeout = 5000;
  server.requestTimeout = 5000;
  server.maxConnections = 8;
  const ready = new Promise((resolve, reject) => {
    server.once('error', () => reject(failure('sms_listener_unavailable')));
    server.listen({host:config.listen, port:config.port, exclusive:true}, () => {
      server.on('error', () => {});
      timer = setTimeout(() => finish(failure(seen || 'sms_otp_timeout')), timeoutMs);
      resolve();
    });
  });
  return {ready, code, close:() => finish(failure('sms_otp_closed'))};
}
// END openSmsOtp
async function nativeState(preflight, allowHostedTray = false) {
  const args = allowHostedTray ? ['--hosted-tray'] : [];
  return JSON.parse((await run(preflight, args, {timeout:10000})).stdout);
}
async function launchIvanti(launcher) {
  try {
    const result = JSON.parse((await run(launcher, [], {timeout:10000,maxBuffer:8192})).stdout);
    return result.status === 'started';
  } catch {return false;}
}
async function restartIvanti(restart) {
  try {
    const result = JSON.parse((await run(restart, [], {timeout:15000,maxBuffer:8192})).stdout);
    return ['exited','already_exited'].includes(result.status);
  } catch {return false;}
}
async function exitIvanti(menuExit) {
  try {
    const result = JSON.parse((await run(menuExit, [], {timeout:20000,maxBuffer:8192})).stdout);
    return ['exited','already_exited'].includes(result.status);
  } catch {return false;}
}
async function readyNativeState(preflight, launcher) {
  let state = await nativeState(preflight, true);
  if (!state.axTrusted || state.ivantiRunning) return state;
  if (!await launchIvanti(launcher)) return state;
  for (let i = 0; i < 20; i++) {
    await delay(500);
    state = await nativeState(preflight, true);
    if (state.ivantiRunning && state.trayObserved && state.exactProfile) return state;
  }
  return state;
}
async function recoverNativeState(preflight, restart, menuExit, launcher) {
  // Preserve normal app termination as the first choice.  If it does not
  // complete, use the Ivanti status menu's exact Exit action once; the helper
  // never force-quits, touches services, activates a window, or emits input.
  if (!await restartIvanti(restart) && !await exitIvanti(menuExit)) return null;
  await delay(2000);
  return readyNativeState(preflight, launcher);
}
async function hideIvanti(hider) {
  // Window suppression is intentionally best-effort: it must never interrupt
  // authentication or change the connection outcome.
  await run(hider, [], {timeout:10000,maxBuffer:8192}).catch(() => {});
}
async function dismissNativeTimeout(dismissTimeout) {
  try {
    const result = JSON.parse((await run(dismissTimeout, [], {timeout:10000,maxBuffer:8192})).stdout);
    return ['dismissed','absent'].includes(result.status) ? result.status : 'unavailable';
  } catch {return 'unavailable';}
}
function nativeConnected(state) {
  return state.trayObserved && state.exactProfile && state.profileDisconnectAvailable && !state.profileConnectAvailable && !state.noActiveConnections;
}
function nativeInactive(state) {
  return Boolean(state.hostedInactiveConfirmed) || (state.trayObserved && state.exactProfile && state.noActiveConnections && state.profileConnectAvailable && !state.profileDisconnectAvailable);
}
async function sshCheck(independent = false) {
  const options = independent ? ['-o','ControlMaster=no','-o','ControlPath=none','-o','ClearAllForwardings=yes'] : [];
  await run('/usr/bin/ssh', ['-o','BatchMode=yes','-o','ConnectTimeout=7','-o','ConnectionAttempts=1',...options,loadSettings().sshTarget,'hostname'], {timeout:9500});
}
async function ivantiLogInactive(state) {
  if (!state.ivantiRunning || !state.ivantiPid || state.pulseNetworkUp || state.pulseKaistNetwork) return false;
  let fh;
  try {
    fh = await fs.open('/private/var/log/Pulse Secure/Logging/ISACEvents.log', 'r');
    const {size} = await fh.stat();
    const length = Math.min(size, 262144);
    const buffer = Buffer.alloc(length);
    await fh.read(buffer, 0, length, size - length);
    const lines = buffer.toString('utf8').split(/\r?\n/);
    if (size > length) lines.shift();
    let last = 'unknown';
    for (const raw of lines) {
      const line = raw.trim();
      if (/\[Service\] - Ivanti Secure Access Service stopping$/.test(line)) {last = 'stopping';continue;}
      if (/\[Service\] - Ivanti Secure Access Service starting$/.test(line)) {last = 'service_started';continue;}
      const ui = /\[UI\] - UI provider registered - Process: Ivanti Secure Access \(PID: (\d+)\)$/.exec(line);
      if (ui) {
        if (Number(ui[1]) === state.ivantiPid && last === 'service_started') last = 'ui_ready';
        continue;
      }
      if (/\[VPN\] - (?:Downloading manifest file for SetupClient|SetupClient manifest file download successful)$/.test(line)) {
        last = 'connecting';continue;
      }
      const sa = /\[State\] - (?:\[ERROR\] )?Connection 'SA \(kvpn\.kaist\.ac\.kr\)' - ([a-z ]+)$/.exec(line);
      if (sa) {last = sa[1].trim();continue;}
      if (/\[State\] - /.test(line)) last = 'other';
    }
    return last === 'disconnected' || last === 'ui_ready';
  } catch {return false;}
  finally {if (fh) await fh.close().catch(() => {});}
}
async function hostedRecoveryConfirmed(state) {
  // During login or an Ivanti state transition, a missing menu is not proof
  // that the connection is down. Even a stale Disconnect/Connect snapshot
  // must never interrupt a tunnel that still reaches the SSH target.
  // When macOS 27 hides the hosted status item (e.g. auto-hidden menu bar),
  // confirm the inactive state from Ivanti's event log and SystemConfiguration.
  const inactive = nativeInactive(state) || (!state.trayObserved && await ivantiLogInactive(state));
  if (!inactive) return false;
  // Since 2026-12-28 the SSH target can be a Tailscale address that answers without
  // the KAIST VPN; its reachability then says nothing about the Ivanti tunnel.
  if (await sshTargetBypassesIvanti()) return true;
  return !(await sshCheck(true).then(()=>true,()=>false));
}
async function sshTargetBypassesIvanti() {
  try {
    const ssh = await run('/usr/bin/ssh',['-G','--',loadSettings().sshTarget],{timeout:2000});
    const host = (/^hostname (\S+)$/m.exec(ssh.stdout)?.[1] || '').toLowerCase();
    const v4 = /^100\.(\d+)\.\d+\.\d+$/.exec(host);
    return Boolean(v4 && Number(v4[1]) >= 64 && Number(v4[1]) <= 127) || /^fd7a:115c:a1e0:/.test(host) || /\.ts\.net$/.test(host);
  } catch {return false;}
}
async function verifySsh() {
  stage = 'ssh';
  try {await sshCheck();}
  catch {stop('ssh_check_failed');}
}
async function ivantiRouteActive(state) {
  if (!state.hostedTraySupported || !state.pulseKaistNetwork) return false;
  try {
    const target = loadSettings().sshTarget;
    const ssh = await run('/usr/bin/ssh',['-G','--',target],{timeout:2000});
    const host = /^hostname (\S+)$/m.exec(ssh.stdout)?.[1];
    if (!host) return false;
    const route = await run('/sbin/route',['-n','get','-inet',host],{timeout:3000});
    return /^\s*interface: utun\d+$/m.test(route.stdout);
  } catch {return false;}
}
async function authState(page) {
  return page.evaluate(() => {
    if (location.origin !== 'https://kvpn.kaist.ac.kr') return 'unexpected_origin';
    if (document.body?.innerText.includes('Invalid username or password.')) return 'credentials_rejected';
    if (document.title === 'Confirmation') return 'confirmation';
    if (location.pathname === '/download/') return 'download';
    if (location.pathname.startsWith('/dana/user/')) return 'portal';
    return 'authentication';
  });
}
async function waitAuthentication(page) {
  await page.waitForFunction(() => document.title === 'Confirmation' || location.pathname === '/download/' || location.pathname.startsWith('/dana/user/') || document.body?.innerText.includes('Invalid username or password.'), {}, {timeout:30000});
  let state = await authState(page);
  if (state === 'confirmation') {
    const message = await page.locator('body').innerText();
    if (!message.includes('Continue will result in termination of the other session.')) stop('unexpected_session_confirmation');
    // The user authorized reconnecting this account. Native preflight was inactive.
    // Handle the continuation immediately; do not leave the OTP challenge waiting.
    await page.getByRole('button', {name:'Continue the session',exact:true}).click();
    await page.waitForFunction(() => location.pathname === '/download/' || location.pathname.startsWith('/dana/user/') || document.body?.innerText.includes('Invalid username or password.'), {}, {timeout:30000});
    state = await authState(page);
  }
  if (state === 'credentials_rejected') stop('credentials_rejected');
  if (!['portal','download'].includes(state)) stop('authentication_not_completed');
  await page.waitForFunction(() => location.pathname === '/download/' || !!document.getElementById('1-header'), {}, {timeout:15000});
}
async function acknowledgeSignInNotice(page) {
  // Since 2026-10-28 KVPN can show a Pre Sign-In Notification (Proceed/Decline) before the
  // login form, e.g. the 2026-11-01 power-outage notice. Proceed only past an informational
  // notice; a notice asking for agreement stops for a person.
  const proceed = page.locator('input[type=submit][name="sn-preauth-proceed"]');
  if (await proceed.count() === 0) return;
  const notice = page.locator('textarea[name="sn-preauth-text"]');
  if (await proceed.count() !== 1 || await notice.count() !== 1 || await proceed.inputValue() !== 'Proceed') stop('unexpected_sign_in_notice');
  if (/동의|서약|agree|consent|terms of/i.test(await notice.inputValue())) stop('sign_in_notice_needs_consent');
  const destination = await proceed.evaluate(button => button.hasAttribute('formaction') ? button.formAction : button.form?.action || location.href);
  if (!originIs(destination, ORIGIN)) stop('unexpected_login_action');
  await proceed.click();
  await page.waitForFunction(() => document.readyState !== 'loading' && !document.querySelector('[name="sn-preauth-proceed"]'), {}, {timeout:30000});
  if (!originIs(page.url(), ORIGIN)) stop('unexpected_login_origin');
}
async function authenticate(page) {
  const {smsOtp} = loadSettings();
  // --sms-first: the monitor found the Gmail connector unreachable, so every login in this run asks by SMS.
  let method = process.argv.includes('--sms-first') && smsOtp ? 'sms' : 'email';
  for (const wait of [0,10000,30000]) {
    if (wait) await delay(wait);
    await page.goto(ORIGIN + '/', {waitUntil:'domcontentloaded'});
    if (new URL(page.url()).origin !== ORIGIN) stop('unexpected_login_origin');
    if (['portal','download'].includes(await authState(page))) return;
    await acknowledgeSignInNotice(page);
    if (await page.getByPlaceholder('User name',{exact:true}).count() !== 1 || await page.getByPlaceholder('Password',{exact:true}).count() !== 1) stop('unexpected_login_form');
    let secret = '', receipt;
    try {
      for (const [service,placeholder] of [['username','User name'],['password','Password']]) {
        if (!originIs(page.url(), ORIGIN)) stop('unexpected_login_origin');
        secret = (await run('/usr/bin/security', ['find-generic-password','-s','kaist-vpn-monitor.' + service,'-w'])).stdout.replace(/\n$/,'');
        if (!originIs(page.url(), ORIGIN)) stop('unexpected_login_origin');
        await page.getByPlaceholder(placeholder,{exact:true}).fill(secret);secret = '';
      }
      const realm = await page.locator('select').evaluateAll(es => es.map(e => e.selectedOptions[0]?.textContent.trim()));
      if (!realm.includes('KAIST Members')) stop('unexpected_realm');
      if (!originIs(page.url(), ORIGIN)) stop('unexpected_login_origin');
      const login = page.getByRole('button',{name:'LOGIN',exact:true});
      const destination = await login.evaluate(button => button.hasAttribute('formaction') ? button.formAction : button.form?.action || location.href);
      if (!originIs(destination, ORIGIN)) stop('unexpected_login_action');
      attempts++;
      await login.click();
      const frame = await emailFrame(page);
      const sms = method === 'sms';
      const option = frame.locator(sms ? '.sms .title' : '.email .title');
      if (await option.count() !== 1) stop(sms ? 'sms_method_unavailable' : 'email_method_unavailable');
      if (!originIs(page.url(), ORIGIN) || !originIs(frame.url(), OTP_ORIGIN)) stop('unexpected_otp_origin');
      if (sms) {
        // The portal says an SMS can take about a minute to arrive.
        const listener = openSmsOtp(smsOtp, Date.now(), 150000);
        try {
          await listener.ready;
          await option.click();
          emit({status:'authenticating',stage:'sms',attempts});
          receipt = {status:'received',code:await listener.code};
        } catch (error) {
          const timedOut = ['sms_otp_timeout','sms_otp_stale'].includes(error.safeReason);
          if (timedOut && attempts < 3) continue;
          stop(error.safeReason || 'sms_otp_unavailable');
        } finally {listener.close();}
      } else {
        const scope = {capturedAtMs:Date.now(), otpSender:loadSettings().otpSender};
        await option.click();
        emit({status:'authenticating',stage:'email',attempts});
        try {
          receipt = {status:'received',code:await waitConnectorOtp(scope)};
        } catch (error) {
          const timedOut = error.safeReason === 'connector_email_timeout';
          // After an OTP mail timeout or a Gmail connector failure, later logins in this run ask for the code by SMS.
          if (smsOtp) method = 'sms';
          if ((timedOut || smsOtp) && attempts < 3) continue;
          stop(timedOut ? 'connector_email_timeout' : 'connector_email_unavailable');
        }
      }
      if (receipt.status !== 'received') stop('fresh_email_unavailable');
      if (!originIs(page.url(), ORIGIN) || frame.isDetached() || !originIs(frame.url(), OTP_ORIGIN)) stop('unexpected_otp_origin');
      try {await frame.getByRole('textbox').fill(receipt.code);} finally {receipt.code = '';}
      await frame.getByRole('button',{name:'Login',exact:true}).click();
      await waitAuthentication(page);
      return;
    } finally {secret = '';if (receipt) receipt.code = '';}
  }
  stop('authentication_attempts_exhausted');
}
async function handoff(page, launcher) {
  stage = 'launcher';
  const step = async (name, action) => {
    try {return await action();}
    catch {stop('launcher_' + name + '_failed');}
  };
  const seen = new Set();
  let delivered = false, deliveryFailed = false;
  const deliver = url => {
    if (!url.startsWith('pulsesecure:') || seen.has(url)) return;
    if (seen.size >= 3) {deliveryFailed = true;return;}
    seen.add(url);
    const child = spawn(launcher, [], {env:{KVPN_PRIVATE_PIPE:'1'},stdio:['pipe','pipe','ignore']});
    let output = '';
    child.stdout.on('data', chunk => output += chunk.toString());
    child.on('error', () => {deliveryFailed = true;});
    child.stdin.on('error', () => {deliveryFailed = true;});
    child.on('close', code => {
      try {delivered ||= code === 0 && JSON.parse(output).status === 'launcher_request_delivered';}
      catch {deliveryFailed = true;}
    });
    child.stdin.end(url);
  };
  const observe = async target => {
    const cdp = await context.newCDPSession(target);
    await cdp.send('Page.enable');
    const {frameTree} = await cdp.send('Page.getFrameTree');
    cdp.on('Page.frameRequestedNavigation', event => {
      if (allowedLauncher(event.url,target.url(),event.frameId,frameTree.frame.id)) deliver(event.url);
    });
  };
  await step('observe', () => observe(page));
  const awaitDelivery = async seconds => {
    for (let i=0;i<seconds && !delivered && !deliveryFailed;i++) await delay(1000);
    return delivered;
  };
  let portalLoadFailed = false;
  try {if(!await portalReady(page))await page.goto(ORIGIN + '/dana/user/', {waitUntil:'domcontentloaded'});}
  catch {portalLoadFailed = true;}
  // The portal can launch PulseApplicationLauncher immediately during this
  // navigation, which aborts Chromium's page load. Observe and hand off that
  // private URI before deciding the portal load failed.
  if (portalLoadFailed || seen.size) {
    if (await awaitDelivery(30)) return;
    stop(deliveryFailed ? 'launcher_delivery_failed' : 'launcher_portal_load_failed');
  }
  // About a second after /dana/user/ loads, the portal moves itself to /download/ and
  // launches the client. When that lands during the DOM steps below they fail
  // (launcher_start_click_failed on 2026-11-03 and 2026-11-06); accept that launch instead.
  try {
    await step('client_section', () => page.locator('[id="1-header"]').waitFor({state:'visible',timeout:15000}));
    if (new URL(page.url()).origin !== ORIGIN) stop('unexpected_portal_origin');
    await step('client_section_validate', () => page.locator('[id="1-header"]').evaluate(h => {
      if (!/Client Application Sessions|클라이언트 응용프로그램 세션/.test(h.textContent)) throw new Error('Unexpected client section');
      if (h.nextElementSibling.classList.contains('collapsed')) h.click();
    }));
    await step('start_control', () => page.locator('#client_card_start_button').waitFor({state:'visible'}));
    await step('start_click', () => page.locator('#client_card_start_button').evaluate(e => e.click()));
  } catch (error) {
    if (!error.safeReason?.startsWith('launcher_') || !await awaitDelivery(30)) throw error;
    return;
  }
  await awaitDelivery(30);
  if (!delivered) stop(deliveryFailed ? 'launcher_delivery_failed' : 'launcher_request_missing');
}
async function main() {
  loadSettings();
  if (!healthCheckOnly && !process.argv.includes('--connector-otp')) stop('use_monitor_for_recovery');
  await fs.mkdir(runtime,{recursive:true,mode:0o700});
  await fs.chmod(runtime,0o700);
  const lockPath = path.join(runtime,'run.lock');
  try {lock = await fs.open(lockPath,'wx',0o600);}
  catch (error) {
    if (error.code !== 'EEXIST') throw error;
    const owner = Number((await fs.readFile(lockPath,'utf8')).trim());
    if (!Number.isSafeInteger(owner) || owner <= 0) stop('lock_owner_unavailable');
    let ownerMissing = false;
    try {process.kill(owner,0);} catch (probe) {ownerMissing = probe.code === 'ESRCH';}
    if (!ownerMissing) stop('existing_run_lock');
    await fs.unlink(lockPath);
    lock = await fs.open(lockPath,'wx',0o600);
  }
  await lock.writeFile(String(process.pid));
  const preflight = await helper('preflight');
  if (healthCheckOnly) {
    stage = 'native';
    const state = await nativeState(preflight);
    if (!state.axTrusted) stop('accessibility_unavailable');
    if (nativeConnected(state) || await ivantiRouteActive(state)) {
      await verifySsh();
      emit({status:'connected',native:'SA',ssh:'ok',attempts:0,reusedConnection:true});
    } else {
      emit({status:'needs_recovery',stage:'native',reason:nativeInactive(state) ? 'native_inactive' : 'native_state_unavailable',attempts:0});
      process.exitCode = 2;
    }
    return;
  }
  const before = await nativeState(preflight);
  if (!before.axTrusted) stop('accessibility_unavailable');
  if (await ivantiRouteActive(before)) {
    await verifySsh();emit({status:'connected',native:'SA',ssh:'ok',attempts:0,reusedConnection:true});return;
  }
  if (before.hostedTraySupported && before.pulseNetworkUp) stop('native_state_pending');
  const ivantiLauncher = await helper('launch-ivanti');
  const ivantiRestarter = await helper('restart-ivanti');
  const ivantiMenuExit = await helper('exit-ivanti');
  const ivantiHider = await helper('hide-ivanti');
  let initial = await readyNativeState(preflight,ivantiLauncher);
  if (initial.hostedTraySupported && !nativeConnected(initial)) {
    if (!initial.axTrusted) stop('accessibility_unavailable');
    if (initial.pulseNetworkUp || !await hostedRecoveryConfirmed(initial)) stop('native_state_pending');
    if (!nativeInactive(initial)) initial = {...initial, hostedInactiveConfirmed: true};
  } else if (!nativeConnected(initial) && !nativeInactive(initial) && initial.axTrusted && initial.ivantiRunning) {
    const recovered = await recoverNativeState(preflight,ivantiRestarter,ivantiMenuExit,ivantiLauncher);
    if (!recovered) stop('native_restart_failed');
    initial = recovered;
  }
  if (!nativeConnected(initial)) await hideIvanti(ivantiHider);
  if (!initial.axTrusted || (!initial.hostedInactiveConfirmed && (!initial.trayObserved || !initial.exactProfile))) stop('native_state_unavailable');
  if (nativeConnected(initial)) {
    await verifySsh();emit({status:'connected',native:'SA',ssh:'ok',attempts:0,reusedConnection:true});return;
  }
  if (!nativeInactive(initial)) stop('native_state_indeterminate');
  const launcher = await helper('open-launcher');
  const dismissTimeout = await helper('dismiss-timeout');
  stage = 'browser';
  const {chromium} = require('playwright-core');
  proxy = await startVpnProxy();
  context = await chromium.launchPersistentContext(path.join(runtime,'chrome-profile'),{channel:'chrome',headless:true,chromiumSandbox:true,serviceWorkers:'block',proxy:{server:proxy.url,bypass:'<-loopback>'},args:['--disable-quic'],viewport:{width:1280,height:900}});
  await context.route('**/*', route => {
    const request = route.request();
    let mainNavigation;
    try {mainNavigation = request.isNavigationRequest() && !request.frame().parentFrame();}
    catch {return route.abort();}
    return allowedRequest(request.url(),mainNavigation) ? route.continue() : route.abort();
  });
  const page = context.pages()[0] || await context.newPage();page.setDefaultTimeout(15000);
  page.on('dialog', dialog => dialog.dismiss().catch(() => {}));
  stage = 'authentication';
  await authenticate(page);
  await handoff(page,launcher);
  await delay(1000);
  await hideIvanti(ivantiHider);
  stage = 'native';
  let connected = false;
  const nativeDeadline = Date.now() + 180000;
  while (Date.now() < nativeDeadline) {
    const state = await nativeState(preflight);
    if (nativeConnected(state) || await ivantiRouteActive(state)) {connected = true;break;}
    // A post-launch 1382 sheet can mask the tray's Disconnect item even when
    // the native SA connection has succeeded.  Dismiss only that exact sheet;
    // never press Retry or interact with any credential/OTP UI.
    if (await dismissNativeTimeout(dismissTimeout) === 'dismissed') {
      await delay(250);
      continue;
    }
    await delay(1000);
  }
  if (!connected) stop('native_connection_not_verified');
  await verifySsh();
  emit({status:'connected',native:'SA',ssh:'ok',attempts,reusedConnection:false});
}
main().catch(error => {
  emit({status:'blocked',stage,reason:error.safeReason || 'operation_failed',attempts});process.exitCode = 1;
}).finally(async () => {
  if (context) await context.close().catch(() => {});
  if (proxy) await proxy.close().catch(() => {});
  if (lock) {await lock.close();await fs.unlink(path.join(runtime,'run.lock'));}
});
