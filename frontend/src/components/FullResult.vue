<template>
  <div class="full-result">
    <div class="full-result__status">
      <span v-if="meta" class="status-chip">
        {{ meta.video_model }} <span class="status-dot">&middot;</span> {{ meta.video_sec }}s
        <span class="status-dot">&middot;</span> fuse: {{ meta.fuse_model }}
      </span>
      <span v-else-if="busy" class="status-chip status-chip--busy">Running the full pipeline&hellip;</span>
      <span v-else class="status-chip status-chip--idle">Idle</span>
    </div>

    <p v-if="error" class="full-result__error">{{ error }}</p>

    <template v-else-if="busy">
      <p class="full-result__placeholder">
        Running video + audio (STT) + subtitles (OCR), then fusing&hellip; first run also downloads models.
      </p>
    </template>

    <template v-else-if="result">
      <!-- Fused summary: the headline output -->
      <section class="pane pane--primary">
        <h3 class="pane__title">Fused Summary <span class="pane__tag">dialogue-first</span></h3>
        <p v-if="result.fused_summary" class="pane__text">{{ result.fused_summary }}</p>
        <p v-else class="pane__muted">
          No fused summary{{ metaFuseError ? ` — ${metaFuseError}` : '' }}.
        </p>
      </section>

      <div class="pane-grid">
        <section class="pane">
          <h3 class="pane__title">Visual scene <span class="pane__tag">video model</span></h3>
          <p class="pane__text" :class="{ 'pane__muted': !result.video_description }">
            {{ result.video_description || '(none)' }}
          </p>
        </section>

        <section class="pane">
          <h3 class="pane__title">Spoken dialogue <span class="pane__tag">STT</span></h3>
          <pre class="pane__pre" :class="{ 'pane__muted': !transcriptText }">{{ transcriptText || '(no speech detected)' }}</pre>
        </section>

        <section class="pane">
          <h3 class="pane__title">On-screen subtitles <span class="pane__tag">OCR</span></h3>
          <pre class="pane__pre" :class="{ 'pane__muted': !subtitlesText }">{{ subtitlesText || '(no captions detected)' }}</pre>
        </section>
      </div>
    </template>

    <p v-else class="full-result__placeholder">
      Run the full pipeline to see the fused summary plus each source stream.
    </p>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  result: Object,
  error: String,
  busy: Boolean,
})

const meta = computed(() => props.result?.meta ?? null)
const metaFuseError = computed(() => props.result?.meta?.fuse_error || '')
const transcriptText = computed(() => props.result?.transcript?.text || '')
const subtitlesText = computed(() => props.result?.subtitles?.text || '')
</script>

<style scoped>
.full-result {
  display: flex;
  flex-direction: column;
  gap: 16px;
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
.status-chip--busy { color: var(--color-amber); border-color: var(--color-amber-dim); }
.status-chip--idle { color: var(--color-text-muted); border-color: var(--color-border); }

.pane {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 16px 18px;
}
.pane--primary {
  border-color: var(--color-amber-dim);
  background: var(--color-surface-raised);
}
.pane__title {
  font-family: var(--font-mono);
  font-size: 12px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--color-text-muted);
  margin: 0 0 10px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.pane__tag {
  font-size: 10px;
  color: var(--color-teal);
  border: 1px solid var(--color-teal-dim);
  padding: 1px 6px;
  border-radius: var(--radius-sm);
  letter-spacing: 0.04em;
  text-transform: none;
}
.pane--primary .pane__tag { color: var(--color-amber); border-color: var(--color-amber-dim); }
.pane__text {
  font-size: 15px;
  line-height: 1.6;
  margin: 0;
  white-space: pre-wrap;
}
.pane--primary .pane__text { font-size: 16px; }
.pane__pre {
  font-family: var(--font-mono);
  font-size: 12.5px;
  line-height: 1.5;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}
.pane__muted { color: var(--color-text-muted); }
.full-result__error { color: var(--color-danger); font-size: 14px; margin: 0; }
.full-result__placeholder { color: var(--color-text-muted); font-size: 14px; margin: 0; }

.pane-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 14px;
}
@media (min-width: 720px) {
  .pane-grid { grid-template-columns: 1fr 1fr; }
  .pane-grid .pane:first-child { grid-column: 1 / -1; }
}
</style>
