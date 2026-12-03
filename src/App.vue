<script setup lang="ts">
import { computed, reactive, ref, shallowRef, watch } from 'vue'
import HelpDialog from './components/HelpDialog.vue'
import { bootError, bootStage, bootState, compute, restartEngine } from './engineClient'
import { viewLabels } from './help'
import type { EngineRequest, EngineResult, Stage, View } from './types'
import type { LabState } from './urlState'
import { clampK, parseState, toSearch, VIEWS } from './urlState'
import PreprocessView from './views/PreprocessView.vue'
import SemiView from './views/SemiView.vue'
import UnsupervisedView from './views/UnsupervisedView.vue'

const REPO_URL = 'https://github.com/AlexFractalNode/cluster-lab'

const state = reactive<LabState>(parseState(location.search))
const result = shallowRef<EngineResult | null>(null)
const error = ref('')
const busy = ref(false)
const showHelp = ref(false)

// Accuracy of every semi-supervised stage computed so far (the staircase).
const semiHistory = reactive<Partial<Record<Stage, number>>>({})
const semiHistoryPct = ref<number | null>(null)

function requestFor(s: LabState): EngineRequest {
  if (s.view === 'preprocess')
    return { op: 'preprocess', k: s.k }
  if (s.view === 'unsupervised')
    return { op: 'unsupervised', k: s.k }
  return { op: 'semi', stage: s.stage, pct: s.pct }
}

let latestRun = 0

async function run() {
  const runId = ++latestRun
  busy.value = true
  try {
    const response = await compute(requestFor(state))
    if (response === null || runId !== latestRun) // replaced by a newer request
      return
    if (response.ok) {
      result.value = response
      error.value = ''
      if (response.op === 'semi') {
        semiHistory[response.stage] = response.accuracy
        if (response.stage === 'partial')
          semiHistoryPct.value = response.pct
      }
    }
    else {
      error.value = response.message
    }
  }
  catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  }
  finally {
    if (runId === latestRun)
      busy.value = false
  }
}

let timer: ReturnType<typeof setTimeout> | undefined
function schedule() {
  clearTimeout(timer)
  timer = setTimeout(run, 120)
}

watch(() => toSearch(state), (search) => {
  history.replaceState(null, '', search)
  schedule()
})
history.replaceState(null, '', toSearch(state))
run()

function set(patch: Partial<LabState>) {
  Object.assign(state, patch)
}

function selectView(view: View) {
  if (view === state.view)
    return
  state.k = clampK(view, null)
  state.view = view
}

function retry() {
  restartEngine()
  run()
}

const preprocessResult = computed(() => result.value?.op === 'preprocess' ? result.value : null)
const semiResult = computed(() => result.value?.op === 'semi' ? result.value : null)
const unsupervisedResult = computed(() => result.value?.op === 'unsupervised' ? result.value : null)

const labState = computed(() => {
  if (bootState.value === 'error')
    return 'error'
  if (error.value)
    return 'error'
  if (bootState.value === 'loading' || !result.value || busy.value)
    return 'loading'
  return 'ready'
})
</script>

<template>
  <div
    class="lab"
    :class="{ 'lab--embed': state.embed }"
    data-verify-unit="lab"
    :data-verify-state="labState"
    :data-verify-error="labState === 'error' ? (bootError || error) : undefined"
    :data-view="state.view"
    :data-busy="busy"
  >
    <header v-if="!state.embed" class="lab__header">
      <div>
        <h1>Cluster Lab</h1>
        <p>K-Means als Werkzeug – mit echtem scikit-learn im Browser, Code aus Notebook 07.</p>
      </div>
      <div class="lab__actions">
        <button type="button" class="btn" data-testid="open-help" @click="showHelp = true">Hilfe</button>
        <a class="btn" :href="REPO_URL" target="_blank" rel="noopener">Quellcode auf GitHub</a>
      </div>
    </header>

    <nav v-if="!state.embed" class="tabs" role="tablist" aria-label="Bereich">
      <button
        v-for="v in VIEWS"
        :key="v"
        type="button"
        role="tab"
        :aria-selected="state.view === v"
        :class="{ 'is-active': state.view === v }"
        :data-testid="`tab-${v}`"
        @click="selectView(v)"
      >{{ viewLabels[v] }}</button>
    </nav>

    <div v-if="bootState === 'loading'" class="banner" role="status" data-testid="boot">
      <span class="spinner" aria-hidden="true" /> {{ bootStage }}
      <span class="banner__sub">Beim ersten Aufruf dauert das einige Sekunden.</span>
    </div>
    <div v-else-if="bootState === 'error'" class="banner banner--error" role="alert" data-testid="boot-error">
      <span>
        Python konnte nicht gestartet werden: {{ bootError }}
        <span class="banner__sub">Ohne Internet läuft das Lab nur aus dem gebauten Ordner (<code>npm run build</code>, dann <code>npm run preview</code>).</span>
      </span>
      <button type="button" class="btn btn--small" @click="retry">Erneut versuchen</button>
    </div>
    <div v-if="busy && bootState === 'ready'" class="busy" role="status" data-testid="busy">
      <span class="spinner" aria-hidden="true" /> rechnet …
    </div>
    <div v-if="error && bootState !== 'error'" class="banner banner--error" role="alert" data-testid="error">
      {{ error }}
    </div>

    <PreprocessView v-if="state.view === 'preprocess'" :state="state" :result="preprocessResult" :busy="busy" :error="error" @set="set" />
    <SemiView
      v-else-if="state.view === 'semi'"
      :state="state"
      :result="semiResult"
      :history="semiHistory"
      :history-pct="semiHistoryPct"
      :busy="busy"
      :error="error"
      @set="set"
    />
    <UnsupervisedView v-else :state="state" :result="unsupervisedResult" :busy="busy" :error="error" @set="set" />

    <HelpDialog v-if="showHelp" :repo-url="REPO_URL" @close="showHelp = false" />
  </div>
</template>
