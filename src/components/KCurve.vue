<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { pct } from '../format'
import type { GridSearch } from '../types'

// Cross-validated accuracy over k from public/data/gridsearch.json (precomputed with the
// notebook's GridSearchCV; 294 fits are too slow for the browser).
const props = defineProps<{ selected: number }>()
const emit = defineEmits<{ select: [k: number] }>()

const data = ref<GridSearch | null>(null)
const error = ref('')

onMounted(async () => {
  try {
    const response = await fetch(`${import.meta.env.BASE_URL}data/gridsearch.json`)
    if (!response.ok)
      throw new Error(`HTTP ${response.status}`)
    data.value = await response.json()
  }
  catch (e) {
    error.value = `Die vorberechnete Kurve konnte nicht geladen werden (${e instanceof Error ? e.message : String(e)}).`
  }
})

const W = 560
const H = 190
const PAD = { l: 44, r: 12, t: 26, b: 28 }

const geom = computed(() => {
  const g = data.value
  if (!g)
    return null
  const lo = Math.floor(Math.min(...g.mean_cv_accuracy) * 10) / 10
  const hi = 1
  const x = (k: number) => PAD.l + ((k - 2) / 97) * (W - PAD.l - PAD.r)
  const y = (v: number) => PAD.t + (1 - (v - lo) / (hi - lo)) * (H - PAD.t - PAD.b)
  const path = g.k.map((k, i) => `${i ? 'L' : 'M'}${x(k).toFixed(1)},${y(g.mean_cv_accuracy[i]).toFixed(1)}`).join('')
  const ticksY: number[] = []
  for (let v = lo; v <= hi + 1e-9; v += 0.1) ticksY.push(v)
  const best = g.k.indexOf(g.best_k)
  const sel = g.k.indexOf(props.selected)
  return {
    x,
    y,
    path,
    ticksY,
    ticksX: [2, 10, 20, 30, 40, 50, 60, 70, 80, 90, 99],
    best: { k: g.best_k, v: g.mean_cv_accuracy[best] },
    sel: sel >= 0 ? { k: props.selected, v: g.mean_cv_accuracy[sel] } : null,
  }
})

function onClick(event: MouseEvent) {
  const svg = event.currentTarget as SVGSVGElement
  const rect = svg.getBoundingClientRect()
  const px = ((event.clientX - rect.left) / rect.width) * W
  const k = Math.round(2 + ((px - PAD.l) / (W - PAD.l - PAD.r)) * 97)
  emit('select', Math.min(99, Math.max(2, k)))
}
</script>

<template>
  <figure
    class="chart kcurve"
    data-verify-unit="k-curve"
    :data-verify-state="error ? 'error' : data ? 'ready' : 'loading'"
    :data-verify-error="error || undefined"
    :data-verify-count="data?.k.length ?? 0"
  >
    <figcaption class="chart__head">
      <h2>Genauigkeit über k <small>(3-fache Kreuzvalidierung)</small></h2>
      <span class="badge" :title="data ? `GridSearchCV aus Notebook-Zelle 110, erzeugt am ${data.generated}` : undefined">vorberechnet mit Notebook-Code</span>
    </figcaption>
    <p v-if="error" class="banner banner--error" role="alert">{{ error }}</p>
    <div v-else-if="!geom" class="skeleton skeleton--small" aria-hidden="true" />
    <div v-else class="chart__plot">
      <svg :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="`Kurve der Kreuzvalidierungsgenauigkeit; bestes k = ${geom.best.k}`" @click="onClick">
        <g class="chart__grid">
          <template v-for="v in geom.ticksY" :key="v">
            <line :x1="PAD.l" :x2="W - PAD.r" :y1="geom.y(v)" :y2="geom.y(v)" />
            <text :x="PAD.l - 6" :y="geom.y(v) + 4" text-anchor="end">{{ pct(v, 0) }}</text>
          </template>
          <text v-for="k in geom.ticksX" :key="k" :x="geom.x(k)" :y="H - 8" text-anchor="middle">{{ k }}</text>
        </g>
        <path :d="geom.path" class="kcurve__line" />
        <g v-if="geom.sel" class="kcurve__sel">
          <line :x1="geom.x(geom.sel.k)" :x2="geom.x(geom.sel.k)" :y1="PAD.t" :y2="H - PAD.b" />
          <circle :cx="geom.x(geom.sel.k)" :cy="geom.y(geom.sel.v)" r="4" />
        </g>
        <g class="kcurve__best">
          <circle :cx="geom.x(geom.best.k)" :cy="geom.y(geom.best.v)" r="5" />
          <text :x="geom.x(geom.best.k)" :y="geom.y(geom.best.v) - 9" text-anchor="middle">bestes k = {{ geom.best.k }}</text>
        </g>
      </svg>
      <p class="chart__tip">
        Gewählt k = {{ selected }}<template v-if="geom.sel">: {{ pct(geom.sel.v) }}</template>
        · bestes k = {{ geom.best.k }}: {{ pct(geom.best.v) }}, auf dem Testset {{ pct(data!.test_accuracy_best) }}.
        Klick in die Kurve wählt k.
      </p>
      <p class="chart__tip" data-testid="kcurve-provenance">
        Vorberechnet mit scikit-learn {{ data!.sklearn_version }}<template v-if="data!.scipy_version"> / scipy {{ data!.scipy_version }}</template>;
        viele k liegen fast gleichauf.<template v-if="data!.pyodide_check">
          Im Browser (scipy {{ data!.pyodide_check.scipy_version }}) liegen k = {{ data!.pyodide_check.tied_best_k.join(', ') }} exakt gleichauf;
          GridSearchCV nimmt dann das kleinste, k = {{ data!.pyodide_check.best_k }}.</template>
      </p>
    </div>
  </figure>
</template>
