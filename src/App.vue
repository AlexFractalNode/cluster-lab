<script setup lang="ts">
import { bootError, bootStage, bootState } from './engineClient'
</script>

<template>
  <div class="lab" data-verify-unit="lab" :data-verify-state="bootState" :data-verify-error="bootState === 'error' ? bootError : undefined">
    <div v-if="bootState === 'loading'" class="banner" role="status">{{ bootStage }}</div>
    <div v-else-if="bootState === 'error'" class="banner banner--error" role="alert">Python konnte nicht gestartet werden: {{ bootError }}</div>
    <p v-else>Bereit.</p>
  </div>
</template>
