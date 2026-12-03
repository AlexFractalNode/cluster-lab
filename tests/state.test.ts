import { afterEach, describe, expect, it, vi } from 'vitest'
import { defaults, parseState, toSearch } from '../src/urlState'
import type { LabState } from '../src/urlState'

describe('url state', () => {
  it('uses defaults for an empty query', () => {
    expect(parseState('')).toEqual(defaults)
    expect(defaults).toEqual({ view: 'semi', k: 50, stage: 'random', pct: 20, embed: false })
  })

  it('parses the demo contract', () => {
    expect(parseState('?embed=1&view=semi&stage=random')).toMatchObject({ view: 'semi', stage: 'random', embed: true })
  })

  it('falls back on invalid values', () => {
    const s = parseState('?view=x&stage=foo&k=abc&pct=-3')
    expect(s.view).toBe(defaults.view)
    expect(s.stage).toBe(defaults.stage)
    expect(s.k).toBe(defaults.k)
    expect(s.pct).toBe(5)
    expect(s.embed).toBe(false)
  })

  it('clamps k per view', () => {
    expect(parseState('?view=preprocess&k=500').k).toBe(99)
    expect(parseState('?view=preprocess&k=1').k).toBe(2)
    expect(parseState('?view=unsupervised&k=3').k).toBe(10)
    expect(parseState('?view=unsupervised&k=99').k).toBe(30)
    expect(parseState('?view=semi&k=12').k).toBe(50)
    expect(parseState('?view=unsupervised').k).toBe(10)
    expect(parseState('?view=preprocess&k=12.6').k).toBe(13)
  })

  it('clamps pct', () => {
    expect(parseState('?pct=500').pct).toBe(100)
    expect(parseState('?pct=37').pct).toBe(37)
  })

  it('round-trips', () => {
    const states: LabState[] = [
      { view: 'semi', k: 50, stage: 'partial', pct: 35, embed: true },
      { view: 'preprocess', k: 77, stage: 'random', pct: 20, embed: false },
      { view: 'unsupervised', k: 14, stage: 'full', pct: 5, embed: true },
    ]
    for (const s of states)
      expect(parseState(toSearch(s))).toEqual(s)
  })
})

describe('engine client', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.resetModules()
  })

  it('latest wins', async () => {
    const posted: { id: number, request: unknown }[] = []
    class FakeWorker {
      onmessage: ((event: { data: unknown }) => void) | null = null
      onerror: ((event: { message: string }) => void) | null = null
      static last: FakeWorker
      constructor() {
        FakeWorker.last = this
      }

      postMessage(message: { id: number, request: unknown }) {
        posted.push(message)
      }

      reply(id: number, body: unknown) {
        this.onmessage?.({ data: { type: 'result', id, json: JSON.stringify(body) } })
      }

      terminate() {}
    }
    vi.stubGlobal('Worker', FakeWorker)
    const { compute } = await import('../src/engineClient')
    const worker = FakeWorker.last
    worker.onmessage?.({ data: { type: 'ready' } })

    const first = compute({ op: 'semi', stage: 'random', pct: 20 })
    const second = compute({ op: 'semi', stage: 'representatives', pct: 20 })
    const third = compute({ op: 'semi', stage: 'full', pct: 20 })
    expect(posted).toHaveLength(1) // only the running request reached the worker

    worker.reply(posted[0].id, { ok: true, stage: 'random' })
    expect(await first).toMatchObject({ ok: true, stage: 'random' })
    expect(await second).toBeNull() // replaced while waiting

    expect(posted).toHaveLength(2)
    expect(posted[1].request).toMatchObject({ stage: 'full' })
    worker.reply(posted[1].id, { ok: true, stage: 'full' })
    expect(await third).toMatchObject({ ok: true, stage: 'full' })
  })
})

describe('help', () => {
  it('explains every view and labels every stage', async () => {
    const { helpTexts, stageLabels, viewLabels } = await import('../src/help')
    const { STAGES, VIEWS } = await import('../src/urlState')
    expect(Object.keys(helpTexts).sort()).toEqual([...VIEWS].sort())
    expect(Object.keys(viewLabels).sort()).toEqual([...VIEWS].sort())
    expect(Object.keys(stageLabels).sort()).toEqual([...STAGES].sort())
    for (const view of VIEWS) {
      expect(helpTexts[view].intro.length).toBeGreaterThan(40)
      expect(helpTexts[view].items.length).toBeGreaterThan(2)
    }
  })
})

describe('format', () => {
  it('formats German percentages', async () => {
    const { pct } = await import('../src/format')
    expect(pct(0.8333333)).toBe('83,3 %')
    expect(pct(null)).toBe('–')
  })
})
