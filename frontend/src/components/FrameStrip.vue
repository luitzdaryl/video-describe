<template>
  <div class="frame-strip">
    <div class="frame-strip__label">
      <span>SAMPLED FRAMES</span>
      <span class="frame-strip__count" v-if="thumbnails.length">{{ thumbnails.length }} shown</span>
    </div>
    <div class="filmstrip">
      <div class="sprockets" aria-hidden="true"></div>

      <div class="filmstrip__track">
        <div v-if="busy" class="scanline" aria-hidden="true"></div>
        <template v-if="thumbnails.length">
          <div
            v-for="(src, i) in thumbnails"
            :key="src"
            class="frame"
            :style="{ animationDelay: `${i * 60}ms` }"
          >
            <img :src="src" :alt="`Sampled frame ${i + 1}`" />
          </div>
        </template>
        <div v-else class="frame frame--empty">
          <span>{{ busy ? 'Sampling…' : 'No video analyzed yet' }}</span>
        </div>
      </div>

      <div class="sprockets" aria-hidden="true"></div>
    </div>
    <p class="frame-strip__note">
      Shown for reference only &mdash; the model reads the video directly and
      samples/encodes its own frames internally.
    </p>
  </div>
</template>

<script setup>
defineProps({
  thumbnails: { type: Array, default: () => [] },
  busy: Boolean,
})
</script>

<style scoped>
.frame-strip__label {
  display: flex;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.1em;
  color: var(--color-text-muted);
  margin-bottom: 8px;
}

.filmstrip {
  background: #000;
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  overflow: hidden;
}

.sprockets {
  height: 8px;
  background-image: radial-gradient(circle, var(--color-surface) 2.5px, transparent 2.6px);
  background-size: 16px 8px;
  background-repeat: repeat-x;
  background-position: 8px center;
}

.filmstrip__track {
  position: relative;
  display: flex;
  gap: 4px;
  overflow-x: auto;
  padding: 8px 10px;
  min-height: 90px;
}

.frame {
  flex: 0 0 auto;
  width: 120px;
  height: 80px;
  border-radius: 2px;
  overflow: hidden;
  background: var(--color-surface-raised);
  animation: frame-in 0.3s ease backwards;
}

.frame img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.frame--empty {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-muted);
  font-size: 13px;
  animation: none;
}

.scanline {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  background: var(--color-teal);
  box-shadow: 0 0 12px var(--color-teal);
  animation: scan 1.4s linear infinite;
}

.frame-strip__note {
  margin: 8px 2px 0;
  font-size: 11px;
  color: var(--color-text-muted);
  line-height: 1.4;
}

@keyframes scan {
  from {
    left: 0;
  }
  to {
    left: 100%;
  }
}

@keyframes frame-in {
  from {
    opacity: 0;
    transform: translateY(4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (prefers-reduced-motion: reduce) {
  .scanline {
    animation: none;
    left: 0;
  }
  .frame {
    animation: none;
  }
}
</style>
