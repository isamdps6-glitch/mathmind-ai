import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import ts from 'typescript'

const source = readFileSync(new URL('../src/services/backendConnection.ts', import.meta.url), 'utf8')
const compiled = ts.transpileModule(source, { compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ES2022 } }).outputText
const { BackendConnection } = await import(`data:text/javascript;base64,${Buffer.from(compiled).toString('base64')}`)
const ok = () => new Response(JSON.stringify({ status: 'ok' }))
const timings = { retryMs: 1, noticeMs: 1, timeoutMs: 15, maxWaitMs: 65 }

test('simultaneous callers share one health probe and a fresh result is cached', async () => {
  let calls = 0
  const connection = new BackendConnection('/health', { ...timings, fetch: async () => { calls++; await new Promise(r => setTimeout(r, 5)); return ok() } })
  await Promise.all([connection.ensureReady(), connection.ensureReady(), connection.ensureReady()])
  await connection.ensureReady()
  assert.equal(calls, 1)
  assert.equal(connection.getSnapshot(), 'ready')
})

test('sleeping proxy errors, HTML and a network reset recover automatically', async () => {
  let calls = 0
  const states = []
  const connection = new BackendConnection('/health', { ...timings, maxWaitMs: 150, fetch: async () => {
    calls++
    if (calls === 1) return new Response('Waking up', { status: 503 })
    if (calls === 2) return new Response('<html>Starting</html>')
    if (calls === 3) throw new TypeError('network reset')
    return ok()
  } })
  connection.subscribe(() => states.push(connection.getSnapshot()))
  await connection.ensureReady()
  assert.equal(calls, 4)
  assert.ok(states.includes('waiting'))
  assert.equal(states.at(-1), 'ready')
})

test('a stalled probe is aborted and waiting ends at the bounded deadline', async () => {
  let aborted = 0
  const connection = new BackendConnection('/health', { ...timings, fetch: async (_url, init) => new Promise((_resolve, reject) => {
    init.signal.addEventListener('abort', () => { aborted++; reject(new DOMException('Aborted', 'AbortError')) })
  }) })
  await assert.rejects(connection.ensureReady(), /longer than expected/)
  assert.ok(aborted >= 1)
  assert.equal(connection.getSnapshot(), 'unavailable')
})

test('offline state makes no requests and reconnecting can retry successfully', async () => {
  let online = false, calls = 0
  const connection = new BackendConnection('/health', { ...timings, online: () => online, fetch: async () => { calls++; return ok() } })
  await assert.rejects(connection.ensureReady(), /offline/)
  assert.equal(connection.getSnapshot(), 'offline')
  assert.equal(calls, 0)
  online = true
  await connection.ensureReady(true)
  assert.equal(calls, 1)
  assert.equal(connection.getSnapshot(), 'ready')
})

test('a misconfigured health URL stops after one attempt', async () => {
  let calls = 0
  const connection = new BackendConnection('/wrong', { ...timings, fetch: async () => { calls++; return new Response('', { status: 404 }) } })
  await assert.rejects(connection.ensureReady())
  assert.equal(calls, 1)
})

test('health probes are anonymous and uncached', async () => {
  const connection = new BackendConnection('/health', { fetch: async (_url, init) => {
    assert.equal(init.method, 'GET'); assert.equal(init.credentials, 'omit'); assert.equal(init.cache, 'no-store'); assert.equal(init.headers, undefined)
    return ok()
  } })
  await connection.ensureReady()
})

for (const status of [502, 503, 504]) test(`safe read retries once after HTTP ${status} and a fresh probe`, async () => {
  let probes = 0, reads = 0
  const connection = new BackendConnection('/health', { ...timings, fetch: async (url) => {
    if (url === '/health') { probes++; return ok() }
    reads++; return new Response('result', { status: reads === 1 ? status : 200 })
  } })
  assert.equal((await connection.run('/data')).status, 200)
  assert.equal(probes, 2); assert.equal(reads, 2)
})

for (const method of ['POST', 'PUT', 'PATCH', 'DELETE']) test(`${method} is never replayed on a failed response or network reset`, async () => {
  for (const networkError of [false, true]) {
    let writes = 0
    const connection = new BackendConnection('/health', { fetch: async url => {
      if (url === '/health') return ok()
      writes++
      if (networkError) throw new TypeError('network reset')
      return new Response('', { status: 503 })
    } })
    if (networkError) await assert.rejects(connection.run('/write', { method }))
    else assert.equal((await connection.run('/write', { method })).status, 503)
    assert.equal(writes, 1)
  }
})

test('auth, validation and rate-limit errors are returned without retries', async () => {
  for (const status of [401, 403, 422, 429]) {
    let reads = 0
    const connection = new BackendConnection('/health', { fetch: async url => {
      if (url === '/health') return ok()
      reads++; return new Response('', { status })
    } })
    assert.equal((await connection.run('/data')).status, status)
    assert.equal(reads, 1)
  }
})

test('a cancelled action is not sent after waiting for a healthy server', async () => {
  let writes = 0
  const connection = new BackendConnection('/health', { fetch: async url => {
    if (url === '/health') return ok()
    writes++; return ok()
  } })
  const controller = new AbortController(); controller.abort()
  await assert.rejects(connection.run('/write', { method: 'POST', signal: controller.signal }), { name: 'AbortError' })
  assert.equal(writes, 0)
})
