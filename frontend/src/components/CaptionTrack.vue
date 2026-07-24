<template>
  <div class="caption-track">
    <div class="caption-track__status">
      <span v-if="meta" class="status-chip">
        {{ meta.repo }} <span class="status-dot">&middot;</span> {{ meta.elapsed }}s
      </span>
      <span v-else-if="busy" class="status-chip status-chip--busy">Running&hellip;</span>
      <span v-else class="status-chip status-chip--idle">Idle</span>
    </div>

    <div class="caption-track__body">
      <p v-if="error" class="caption-track__error">{{ error }}</p>
      <p v-else-if="description" class="caption-track__text">{{ description }}</p>
      <p v-else class="caption-track__placeholder">
        {{ busy ? 'Generating description…' : 'The description will appear here once you analyze a video.' }}
      </p>
    </div>

    <p v-if="meta?.prompt" class="caption-track__prompt">Prompt: &ldquo;{{ meta.prompt }}&rdquo;</p>
  </div>
</template>

<script setup>
defineProps({
  description: String,
  error: String,
  busy: Boolean,
  meta: Object,
})
</script>

<style scoped>
.caption-track {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 20px 22px;
  min-height: 180px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.caption-track__status {
  display: flex;
}

.status-chip {
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.06em;
  color: var(--color-teal);
  border: 1px solid var(--color-teal-dim);
  padding: 3px 8px;
  border-radius: var(--radius-sm);
}

.status-chip--busy {
  color: var(--color-amber);
  border-color: var(--color-amber-dim);
}

.status-chip--idle {
  color: var(--color-text-muted);
  border-color: var(--color-border);
}

.caption-track__text {
  font-size: 15px;
  line-height: 1.65;
  margin: 0;
  white-space: pre-wrap;
}

.caption-track__placeholder {
  color: var(--color-text-muted);
  font-size: 14px;
  margin: 0;
}

.caption-track__error {
  color: var(--color-danger);
  font-size: 14px;
  margin: 0;
}

.caption-track__prompt {
  margin: 0;
  font-size: 12px;
  color: var(--color-text-muted);
  border-top: 1px solid var(--color-border);
  padding-top: 12px;
}
</style>
