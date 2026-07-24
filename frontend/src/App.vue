<template>
  <div class="deck">
    <header class="deck__header">
      <div class="deck__brand">
        <span class="deck__brand-mark">&#9679; LOCAL</span>
        <h1>Video&nbsp;Description&nbsp;Bay</h1>
      </div>
      <p class="deck__subtitle">
        Local inference on Apple Silicon via MLX &mdash; video-native temporal
        encoding, not frame-by-frame guesswork. Full mode adds speech (STT) and
        burned-in captions (OCR), fused into one summary.
      </p>
    </header>

    <main class="deck__body">
      <ControlDeck
        :model="form.model"
        :template="form.template"
        :custom-prompt="form.customPrompt"
        :fps="form.fps"
        :max-tokens="form.maxTokens"
        :mode="form.mode"
        :fuse-model="form.fuseModel"
        :stt-model="form.sttModel"
        :words="form.words"
        :language="form.language"
        :models="models"
        :templates="templates"
        :fuse-models="fuseModels"
        :video-file="videoFile"
        :busy="busy"
        @update:model="form.model = $event"
        @update:template="form.template = $event"
        @update:customPrompt="form.customPrompt = $event"
        @update:fps="form.fps = $event"
        @update:maxTokens="form.maxTokens = $event"
        @update:mode="form.mode = $event"
        @update:fuseModel="form.fuseModel = $event"
        @update:sttModel="form.sttModel = $event"
        @update:words="form.words = $event"
        @update:language="form.language = $event"
        @select-file="onSelectFile"
        @run="onRun"
      />

      <section class="viewing-bay">
        <VideoStage :src="videoUrl" :name="videoFile?.name ?? ''" />
        <FrameStrip :thumbnails="result?.thumbnails ?? []" :busy="busy" />
        <FullResult
          v-if="lastRunMode === 'full'"
          :result="result"
          :error="error"
          :busy="busy"
        />
        <CaptionTrack
          v-else
          :description="result?.stdout"
          :error="error"
          :busy="busy"
          :meta="resultMeta"
        />
      </section>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref, computed, onMounted, onBeforeUnmount } from 'vue'
import ControlDeck from './components/ControlDeck.vue'
import VideoStage from './components/VideoStage.vue'
import FrameStrip from './components/FrameStrip.vue'
import CaptionTrack from './components/CaptionTrack.vue'
import FullResult from './components/FullResult.vue'

const models = ref([])
const templates = ref([])
const fuseModels = ref([])
const videoFile = ref(null)
const videoUrl = ref('')
const busy = ref(false)
const error = ref('')
const result = ref(null)
const lastRunMode = ref('video')

const form = reactive({
  model: 'qwen2.5-vl-7b',
  template: 'summary',
  customPrompt: '',
  fps: 1.0,
  maxTokens: 300,
  mode: 'video',
  fuseModel: '',
  sttModel: 'small',
  words: 120,
  language: 'English',
})

const resultMeta = computed(() => {
  if (!result.value) return null
  return {
    repo: result.value.repo,
    elapsed: result.value.elapsed_sec,
    prompt: result.value.prompt,
  }
})

// Prefer a strong general text model for fusion over a vision-only or tiny model.
// Mirrors the backend's fuse._resolve_model preference so the UI default matches.
function pickDefaultFuseModel(list) {
  const prefs = ['gemma4', 'mistral-small', 'gpt-oss', 'llama3.2', 'qwen3', 'mistral', 'gemma', 'qwen2.5:']
  const avoid = (n) => /vl|vision|:0\.5b|:1b/i.test(n) // skip vision + very tiny models
  for (const p of prefs) {
    const hit = list.find((m) => m.toLowerCase().includes(p) && !avoid(m))
    if (hit) return hit
  }
  return list.find((m) => !avoid(m)) || list[0]
}

async function loadOptions() {
  try {
    const [modelsRes, templatesRes, fuseRes] = await Promise.all([
      fetch('/api/models').then((r) => r.json()),
      fetch('/api/templates').then((r) => r.json()),
      fetch('/api/fuse_models').then((r) => r.json()).catch(() => ({ models: [] })),
    ])
    models.value = modelsRes
    templates.value = templatesRes
    fuseModels.value = fuseRes.models || []
    if (!form.fuseModel && fuseModels.value.length) form.fuseModel = pickDefaultFuseModel(fuseModels.value)
  } catch (e) {
    error.value = 'Could not reach the API. Is the FastAPI server running on :8000?'
  }
}

function onSelectFile(file) {
  videoFile.value = file
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
  videoUrl.value = file ? URL.createObjectURL(file) : ''
  result.value = null
  error.value = ''
}

onBeforeUnmount(() => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
})

async function onRun() {
  if (!videoFile.value) {
    error.value = 'Load a video first.'
    return
  }
  busy.value = true
  error.value = ''
  result.value = null
  lastRunMode.value = form.mode

  const body = new FormData()
  body.append('video', videoFile.value)
  body.append('model', form.model)
  body.append('template', form.template)
  body.append('prompt', form.customPrompt)
  body.append('fps', form.fps)
  body.append('max_tokens', form.maxTokens)

  const full = form.mode === 'full'
  if (full) {
    body.append('fuse_model', form.fuseModel)
    body.append('stt_model', form.sttModel)
    body.append('words', form.words)
    body.append('language', form.language)
  }
  const endpoint = full ? '/api/describe_full' : '/api/describe'

  try {
    const res = await fetch(endpoint, { method: 'POST', body })
    if (!res.ok) throw new Error(`Server responded ${res.status}`)
    result.value = await res.json()
    if (!full && result.value.returncode !== 0 && !result.value.stdout) {
      error.value = result.value.stderr || 'The model process failed.'
    }
  } catch (e) {
    error.value = e.message || 'Something went wrong.'
  } finally {
    busy.value = false
  }
}

onMounted(loadOptions)
</script>

<style scoped>
.deck {
  max-width: 1180px;
  margin: 0 auto;
  padding: 40px 28px 80px;
}

.deck__header {
  margin-bottom: 32px;
}

.deck__brand {
  display: flex;
  align-items: baseline;
  gap: 14px;
  flex-wrap: wrap;
}

.deck__brand-mark {
  font-family: var(--font-mono);
  font-size: 12px;
  letter-spacing: 0.12em;
  color: var(--color-amber);
  border: 1px solid var(--color-amber-dim);
  padding: 3px 8px;
  border-radius: var(--radius-sm);
}

.deck__header h1 {
  font-family: var(--font-mono);
  font-size: 26px;
  font-weight: 500;
  margin: 0;
  letter-spacing: -0.01em;
}

.deck__subtitle {
  margin: 10px 0 0;
  color: var(--color-text-muted);
  font-size: 14px;
  max-width: 60ch;
  line-height: 1.5;
}

.deck__body {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 24px;
  align-items: start;
}

.viewing-bay {
  display: flex;
  flex-direction: column;
  gap: 18px;
  min-width: 0;
}

@media (max-width: 860px) {
  .deck__body {
    grid-template-columns: 1fr;
  }
}
</style>
