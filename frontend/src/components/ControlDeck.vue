<template>
  <aside class="control-deck">
    <div class="control-deck__section">
      <label class="control-label">01 &middot; Video</label>
      <label class="dropzone" :class="{ 'dropzone--filled': videoFile }">
        <input type="file" accept="video/*" @change="handleFile" />
        <span v-if="!videoFile">Choose or drop a clip</span>
        <span v-else class="dropzone__filename">{{ videoFile.name }}</span>
      </label>
    </div>

    <div class="control-deck__section">
      <label class="control-label" for="model-select">02 &middot; Model</label>
      <select
        id="model-select"
        :value="model"
        @change="$emit('update:model', $event.target.value)"
      >
        <option v-for="m in models" :key="m.key" :value="m.key">
          {{ m.key }} &middot; ~{{ m.approx_ram_gb }}GB
        </option>
      </select>
      <p class="control-hint">{{ selectedModelNotes }}</p>
    </div>

    <div class="control-deck__section">
      <label class="control-label" for="template-select">03 &middot; Prompt</label>
      <select
        id="template-select"
        :value="template"
        @change="$emit('update:template', $event.target.value)"
      >
        <option v-for="t in templates" :key="t.key" :value="t.key">{{ t.key }}</option>
      </select>
      <textarea
        class="custom-prompt"
        placeholder="Or write a custom prompt (overrides the template above)"
        :value="customPrompt"
        @input="$emit('update:customPrompt', $event.target.value)"
        rows="3"
      ></textarea>
    </div>

    <div class="control-deck__section control-deck__row">
      <div>
        <label class="control-label" for="fps">FPS</label>
        <input
          id="fps"
          type="number"
          min="0.5"
          max="4"
          step="0.5"
          :value="fps"
          @input="$emit('update:fps', Number($event.target.value))"
        />
      </div>
      <div>
        <label class="control-label" for="tokens">Max tokens</label>
        <input
          id="tokens"
          type="number"
          min="50"
          max="800"
          step="50"
          :value="maxTokens"
          @input="$emit('update:maxTokens', Number($event.target.value))"
        />
      </div>
    </div>

    <button class="run-button" :disabled="busy" @click="$emit('run')">
      <span v-if="!busy">&#9654; Analyze video</span>
      <span v-else>Analyzing&hellip;</span>
    </button>
  </aside>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  models: { type: Array, default: () => [] },
  templates: { type: Array, default: () => [] },
  model: String,
  template: String,
  customPrompt: String,
  fps: Number,
  maxTokens: Number,
  videoFile: Object,
  busy: Boolean,
})

const emit = defineEmits([
  'update:model',
  'update:template',
  'update:customPrompt',
  'update:fps',
  'update:maxTokens',
  'select-file',
  'run',
])

const selectedModelNotes = computed(() => {
  const found = props.models.find((m) => m.key === props.model)
  return found?.notes ?? ''
})

function handleFile(e) {
  const file = e.target.files?.[0]
  if (file) emit('select-file', file)
}
</script>

<style scoped>
.control-deck {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  position: sticky;
  top: 24px;
}

.control-label {
  display: block;
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--color-text-muted);
  margin-bottom: 8px;
}

.dropzone {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  border: 1px dashed var(--color-border);
  border-radius: var(--radius-sm);
  padding: 20px 12px;
  cursor: pointer;
  font-size: 13px;
  color: var(--color-text-muted);
  transition: border-color 0.15s ease, color 0.15s ease;
}

.dropzone:hover {
  border-color: var(--color-amber-dim);
  color: var(--color-text);
}

.dropzone--filled {
  border-style: solid;
  border-color: var(--color-amber-dim);
  color: var(--color-text);
}

.dropzone input {
  display: none;
}

.dropzone__filename {
  font-family: var(--font-mono);
  font-size: 12px;
  word-break: break-all;
}

select,
input[type='number'],
textarea {
  width: 100%;
  background: var(--color-surface-raised);
  border: 1px solid var(--color-border);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: 13px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
}

select:focus,
input:focus,
textarea:focus {
  outline: 2px solid var(--color-amber);
  outline-offset: 1px;
}

.custom-prompt {
  margin-top: 10px;
  font-family: var(--font-sans);
  resize: vertical;
}

.control-hint {
  margin: 8px 0 0;
  font-size: 12px;
  color: var(--color-text-muted);
  line-height: 1.4;
}

.control-deck__row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.run-button {
  font-family: var(--font-mono);
  font-size: 13px;
  letter-spacing: 0.04em;
  background: var(--color-amber);
  color: #211a0d;
  border: none;
  border-radius: var(--radius-sm);
  padding: 12px;
  cursor: pointer;
  font-weight: 600;
  transition: filter 0.15s ease;
}

.run-button:hover:not(:disabled) {
  filter: brightness(1.08);
}

.run-button:focus-visible {
  outline: 2px solid var(--color-teal);
  outline-offset: 2px;
}

.run-button:disabled {
  background: var(--color-amber-dim);
  color: var(--color-text-muted);
  cursor: not-allowed;
}
</style>
