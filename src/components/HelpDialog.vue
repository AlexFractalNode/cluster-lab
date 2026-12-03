<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { helpTexts } from '../help'
import { VIEWS } from '../urlState'

// In-app help: explains every area of the lab.
defineProps<{ repoUrl: string }>()
const emit = defineEmits<{ close: [] }>()
const closeButton = ref<HTMLButtonElement | null>(null)
onMounted(() => closeButton.value?.focus())
</script>

<template>
  <div class="dialog-backdrop" @click.self="emit('close')" @keydown.esc="emit('close')">
    <section
      class="dialog dialog--wide"
      role="dialog"
      aria-modal="true"
      aria-labelledby="help-title"
      data-verify-unit="help-dialog"
      data-verify-state="ready"
      :data-verify-count="VIEWS.length"
    >
      <header class="dialog__head">
        <h2 id="help-title">Hilfe</h2>
        <button ref="closeButton" type="button" class="btn btn--small" data-testid="close-help" @click="emit('close')">Schließen</button>
      </header>

      <div class="help">
        <p>
          Das Lab zeigt drei Anwendungen von K-Means aus Notebook 07 (Data Science III, WHZ) – gerechnet mit
          echtem scikit-learn, das per Pyodide im Browser läuft. Datensatz: <code>load_digits</code>
          (1797 Bilder, 8×8 Pixel, Ziffern 0–9), Split wie im Notebook mit <code>random_state=42</code>.
        </p>
        <template v-for="view in VIEWS" :key="view">
          <h3>{{ helpTexts[view].title }}</h3>
          <p>{{ helpTexts[view].intro }}</p>
          <dl>
            <template v-for="[term, text] in helpTexts[view].items" :key="term">
              <dt>{{ term }}</dt>
              <dd>{{ text }}</dd>
            </template>
          </dl>
        </template>

        <h3>Gut zu wissen</h3>
        <ul>
          <li>Der erste Start lädt Python und scikit-learn (einige Sekunden). Danach rechnet alles lokal; Ergebnisse werden für die Sitzung zwischengespeichert.</li>
          <li>Der Link in der Adresszeile enthält alle Einstellungen und lässt sich teilen.</li>
          <li>Die Zahlen stimmen mit den gespeicherten Ausgaben des Notebooks überein (scikit-learn 1.7.0 statt 1.5.0). Weicht eine Zahl ab, steht die Notebook-Zahl daneben.</li>
        </ul>
        <p>
          Ausführliche Dokumentation:
          <a :href="`${repoUrl}/blob/main/docs/BENUTZERHANDBUCH.md`" target="_blank" rel="noopener">Benutzerhandbuch</a> ·
          <a :href="`${repoUrl}/blob/main/docs/ARCHITEKTUR.md`" target="_blank" rel="noopener">Architektur</a> ·
          <a :href="`${repoUrl}/blob/main/docs/ZAHLEN.md`" target="_blank" rel="noopener">Zahlenprotokoll</a>
        </p>
      </div>
    </section>
  </div>
</template>
