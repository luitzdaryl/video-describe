<template>
  <div class="video-stage">
    <div class="video-stage__label">
      <span>SOURCE VIDEO</span>
      <span class="video-stage__name" v-if="name">{{ name }}</span>
    </div>
    <div class="video-stage__frame">
      <video
        v-if="src"
        class="video-stage__player"
        :src="src"
        controls
        playsinline
        preload="metadata"
      ></video>
      <div v-else class="video-stage__empty">
        <span>Load a clip to preview it here</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  src: { type: String, default: '' },
  name: { type: String, default: '' },
})
</script>

<style scoped>
.video-stage {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 16px;
}
.video-stage__label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--color-text-muted);
  margin-bottom: 12px;
}
.video-stage__name {
  text-transform: none;
  letter-spacing: 0;
  color: var(--color-text);
  font-size: 12px;
  word-break: break-all;
  text-align: right;
}
.video-stage__frame {
  background: #000;
  border-radius: var(--radius-sm);
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  aspect-ratio: 16 / 9;
}
.video-stage__player {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}
.video-stage__empty {
  color: var(--color-text-muted);
  font-size: 13px;
}
</style>
