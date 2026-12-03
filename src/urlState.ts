import type { Stage, View } from './types'

// The lab's settings live in the URL so that a link (or the talk's iframe) opens a defined state.
// Contract with the slide deck: ?embed=1&view=semi&stage=random (plus k, pct).

export interface LabState {
  view: View
  k: number
  stage: Stage
  pct: number
  embed: boolean
}

export const VIEWS: readonly View[] = ['preprocess', 'semi', 'unsupervised']
export const STAGES: readonly Stage[] = ['random', 'representatives', 'full', 'partial']

export const defaults: LabState = { view: 'semi', k: 50, stage: 'random', pct: 20, embed: false }

/** Allowed k per view and the value used when the URL has none (semi always uses 50 clusters). */
export const K_RANGE: Record<View, { min: number, max: number, start: number }> = {
  preprocess: { min: 2, max: 99, start: 50 },
  semi: { min: 50, max: 50, start: 50 },
  unsupervised: { min: 10, max: 30, start: 10 },
}

export const PCT_RANGE = { min: 5, max: 100 }

const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, n))

function number(q: URLSearchParams, key: string): number | null {
  const raw = q.get(key)
  if (raw === null || raw.trim() === '')
    return null
  const n = Number(raw)
  return Number.isFinite(n) ? Math.round(n) : null
}

/** Clamps k into the range of a view; used when switching views, too. */
export function clampK(view: View, k: number | null): number {
  const range = K_RANGE[view]
  return k === null ? range.start : clamp(k, range.min, range.max)
}

export function parseState(search: string): LabState {
  const q = new URLSearchParams(search)
  const view = VIEWS.find(v => v === q.get('view')) ?? defaults.view
  const stage = STAGES.find(s => s === q.get('stage')) ?? defaults.stage
  const pct = number(q, 'pct')
  return {
    view,
    k: clampK(view, number(q, 'k')),
    stage,
    pct: pct === null ? defaults.pct : clamp(pct, PCT_RANGE.min, PCT_RANGE.max),
    embed: q.get('embed') === '1',
  }
}

export function toSearch(state: LabState): string {
  const q = new URLSearchParams()
  if (state.embed)
    q.set('embed', '1')
  q.set('view', state.view)
  q.set('k', String(state.k))
  q.set('stage', state.stage)
  q.set('pct', String(state.pct))
  return `?${q.toString()}`
}
