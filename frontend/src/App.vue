<script setup>
import { computed, nextTick, ref } from 'vue'
import { sendChat } from './api'

const suggestions = [
  '用一句话介绍你自己',
  '解释一下 ReAct 模式',
  '帮我写一个周末学习计划',
]

const input = ref('')
const loading = ref(false)
const error = ref('')
const messages = ref([])
const listRef = ref(null)
const textareaRef = ref(null)

const canSend = computed(() => Boolean(input.value.trim()) && !loading.value)
const currentTitle = computed(() => {
  const first = messages.value.find((item) => item.role === 'user')
  if (!first) return '暂无对话'
  return first.content.length > 18
    ? `${first.content.slice(0, 18)}…`
    : first.content
})

function now() {
  return new Date().toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
  })
}

async function scrollToBottom() {
  await nextTick()
  if (listRef.value) {
    listRef.value.scrollTop = listRef.value.scrollHeight
  }
}

function autoResize() {
  const el = textareaRef.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = `${Math.min(el.scrollHeight, 168)}px`
}

function clearChat() {
  messages.value = []
  input.value = ''
  error.value = ''
  loading.value = false
  nextTick(autoResize)
}

async function sendMessage(text) {
  const content = text.trim()
  if (!content || loading.value) return

  const history = messages.value.map((item) => ({
    role: item.role,
    content: item.content,
  }))

  messages.value.push({ role: 'user', content, time: now() })
  input.value = ''
  error.value = ''
  loading.value = true
  nextTick(autoResize)
  await scrollToBottom()

  try {
    const reply = await sendChat(content, history)
    messages.value.push({ role: 'assistant', content: reply, time: now() })
  } catch (err) {
    error.value = err.message || '请求失败，请稍后重试。'
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}

function handleSend() {
  sendMessage(input.value)
}

function handleKeydown(event) {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault()
    handleSend()
  }
}
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand-row">
        <div class="brand-mark">A</div>
        <div class="brand-name">AgentScope</div>
        <button class="icon-button" type="button" title="新对话" @click="clearChat">
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M5 12h14M12 5v14" />
          </svg>
        </button>
      </div>

      <button class="new-chat" type="button" @click="clearChat">
        <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
          <path d="M12 5v14M5 12h14" />
        </svg>
        新对话
      </button>

      <div class="side-section">
        <div class="section-title">会话</div>
        <div class="session-item" :class="{ active: messages.length > 0 }">
          <span class="session-dot"></span>
          <span>{{ currentTitle }}</span>
        </div>
        <div v-if="!messages.length" class="session-empty">还没有对话记录</div>
      </div>

      <div class="side-section">
        <div class="section-title">快捷提问</div>
        <button
          v-for="item in suggestions"
          :key="item"
          class="side-prompt"
          type="button"
          @click="sendMessage(item)"
        >
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M5 12.5l4 4L19 6.5" />
          </svg>
          <span>{{ item }}</span>
        </button>
      </div>

      <div class="sidebar-footer">
        <div class="user-avatar">Y</div>
        <div>
          <div class="user-name">yedou</div>
          <div class="user-sub">本地开发环境</div>
        </div>
      </div>
    </aside>

    <section class="workspace">
      <header class="workspace-header">
        <div class="header-left">
          <span class="crumb">对话</span>
          <span class="header-divider">/</span>
          <span class="header-sub">{{ messages.length ? currentTitle : '新的对话' }}</span>
        </div>
        <span class="env-badge">
          <i aria-hidden="true"></i>
          本地环境
        </span>
      </header>

      <main ref="listRef" class="chat-area">
        <div v-if="!messages.length" class="welcome">
          <div class="hero-row">
            <div class="hero-copy">
              <div class="eyebrow">AGENTSCOPE ASSISTANT</div>
              <h1>需要时，我一直在 🤝</h1>
              <p>基于 AgentScope 构建，输入问题即可开始对话。</p>
            </div>

            <div class="model-card" aria-hidden="true">
              <div class="model-card-glow"></div>
              <div class="model-card-top">liheroAI-mini</div>
              <div class="model-card-title">AgentScope 驱动</div>
              <div class="model-card-foot">工作模型 · 接入即可用</div>
            </div>
          </div>

          <div class="quick-grid">
            <button
              v-for="(item, index) in suggestions"
              :key="item"
              class="quick-card"
              type="button"
              @click="sendMessage(item)"
            >
              <span class="quick-index">0{{ index + 1 }}</span>
              <span class="quick-text">{{ item }}</span>
              <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <path d="M6 18L18 6M9 6h9v9" />
              </svg>
            </button>
          </div>
        </div>

        <div
          v-for="(item, index) in messages"
          :key="index"
          class="row"
          :class="item.role"
        >
          <div class="avatar" :class="item.role" aria-hidden="true">
            {{ item.role === 'user' ? '我' : 'AI' }}
          </div>
          <div class="bubble">
            <div class="message-meta">
              <span>{{ item.role === 'user' ? '你' : '助手' }}</span>
              <time>{{ item.time }}</time>
            </div>
            <div class="message-content">{{ item.content }}</div>
          </div>
        </div>

        <div v-if="loading" class="row assistant">
          <div class="avatar assistant" aria-hidden="true">AI</div>
          <div class="bubble">
            <div class="message-meta"><span>助手</span></div>
            <div class="typing" aria-label="正在思考">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
      </main>

      <footer class="composer-area">
        <div class="composer-inner">
          <div v-if="error" class="error-bar" role="alert">
            <span class="error-icon" aria-hidden="true">!</span>
            <span>{{ error }}</span>
            <button type="button" @click="error = ''" aria-label="关闭错误提示">×</button>
          </div>

          <form class="composer" @submit.prevent="handleSend">
            <button
              class="plus-button"
              type="button"
              title="新对话"
              @click="clearChat"
            >
              <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <path d="M12 5v14M5 12h14" />
              </svg>
            </button>

            <textarea
              ref="textareaRef"
              v-model="input"
              rows="1"
              placeholder="和我聊聊今天吧～"
              :disabled="loading"
              @keydown="handleKeydown"
              @input="autoResize"
            ></textarea>

            <div class="composer-tools">
              <span class="mode-pill active">对话</span>
              <span class="model-mini">liheroAI-mini · 快速</span>
              <button
                class="send-button"
                type="submit"
                :disabled="!canSend"
                aria-label="发送"
              >
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                  <path d="M5 12h13M12 6l6 6-6 6" />
                </svg>
              </button>
            </div>
          </form>

          <div class="composer-hint">
            <span>Enter 发送 · Shift + Enter 换行</span>
            <span>内容由 AI 生成，请注意核实</span>
          </div>
        </div>
      </footer>
    </section>
  </div>
</template>

<style>
:root {
  color-scheme: dark;
  --bg: #101116;
  --sidebar: #16171c;
  --surface: #1c1d23;
  --surface-2: #24252c;
  --border: #30323a;
  --border-soft: #272830;
  --text: #eceef4;
  --muted: #9a9daa;
  --subtle: #747785;
  --accent: #6c9cff;
  --accent-soft: rgba(108, 156, 255, 0.14);
  --shadow: 0 20px 56px rgba(0, 0, 0, 0.42);
}

* {
  box-sizing: border-box;
}

html,
body,
#app {
  height: 100%;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI',
    'PingFang SC', 'Microsoft YaHei', sans-serif;
  -webkit-font-smoothing: antialiased;
}

button,
textarea {
  font: inherit;
}

button {
  color: inherit;
}

.app-shell {
  display: flex;
  height: 100dvh;
  overflow: hidden;
}

/* Sidebar */
.sidebar {
  width: 228px;
  flex: 0 0 228px;
  padding: 20px 14px 16px;
  background: var(--sidebar);
  border-right: 1px solid var(--border-soft);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 4px 6px;
}

.brand-mark {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: linear-gradient(135deg, #7aa4ff, #3f6fe0);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
}

.brand-name {
  flex: 1;
  font-size: 15px;
  font-weight: 650;
  letter-spacing: -0.01em;
}

.icon-button,
.plus-button {
  border: 0;
  background: transparent;
  cursor: pointer;
}

.icon-button {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  color: var(--muted);
}

.icon-button:hover {
  background: var(--surface-2);
  color: var(--text);
}

.icon-button svg,
.plus-button svg {
  width: 18px;
  height: 18px;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.new-chat {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 13px;
  border: 1px solid var(--border);
  border-radius: 11px;
  background: var(--surface);
  color: var(--text);
  font-size: 13px;
  cursor: pointer;
  transition: background 0.16s, border-color 0.16s;
}

.new-chat svg {
  width: 17px;
  height: 17px;
  stroke: var(--accent);
  stroke-width: 1.8;
  stroke-linecap: round;
}

.new-chat:hover {
  background: var(--surface-2);
  border-color: #3d4049;
}

.side-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 0;
}

.section-title {
  padding: 0 8px;
  margin: 8px 0 2px;
  color: var(--subtle);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.05em;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 11px;
  border-radius: 9px;
  color: var(--muted);
  font-size: 12.5px;
  white-space: nowrap;
  overflow: hidden;
}

.session-item.active {
  background: var(--surface-2);
  color: var(--text);
}

.session-dot {
  width: 6px;
  height: 6px;
  flex: 0 0 auto;
  border-radius: 50%;
  background: var(--accent);
}

.session-empty {
  padding: 4px 11px;
  color: var(--subtle);
  font-size: 11px;
}

.side-prompt {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  padding: 9px 11px;
  border: 0;
  border-radius: 9px;
  background: transparent;
  color: var(--muted);
  font-size: 12px;
  text-align: left;
  line-height: 1.5;
  cursor: pointer;
}

.side-prompt:hover {
  background: var(--surface-2);
  color: var(--text);
}

.side-prompt svg {
  width: 14px;
  height: 14px;
  margin-top: 3px;
  flex: 0 0 auto;
  stroke: var(--subtle);
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.sidebar-footer {
  margin-top: auto;
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 14px 8px 2px;
  border-top: 1px solid var(--border-soft);
}

.user-avatar {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: linear-gradient(135deg, #8f9cff, #535fcb);
  color: #fff;
  font-size: 12px;
  font-weight: 700;
}

.user-name {
  font-size: 12.5px;
  font-weight: 600;
}

.user-sub {
  margin-top: 2px;
  color: var(--subtle);
  font-size: 10.5px;
}

/* Workspace */
.workspace {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background:
    radial-gradient(circle at 78% 8%, rgba(108, 156, 255, 0.08), transparent 24%),
    var(--bg);
}

.workspace-header {
  height: 60px;
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 34px;
  border-bottom: 1px solid var(--border-soft);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.crumb {
  color: var(--muted);
  font-size: 13px;
}

.header-divider {
  color: var(--subtle);
  font-size: 12px;
}

.header-sub {
  color: var(--subtle);
  font-size: 12px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 320px;
}

.env-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 11px;
  border: 1px solid var(--border);
  border-radius: 999px;
  color: var(--muted);
  font-size: 11.5px;
}

.env-badge i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #34d399;
  box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.12);
}

.chat-area {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 36px 48px;
  scroll-behavior: smooth;
}

.chat-area::-webkit-scrollbar {
  width: 8px;
}

.chat-area::-webkit-scrollbar-thumb {
  background: #30323a;
  border-radius: 8px;
}

/* Welcome */
.welcome {
  width: min(100%, 880px);
  min-height: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 8px 0 28px;
}

.hero-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 48px;
}

.hero-copy {
  flex: 1;
  min-width: 0;
}

.eyebrow {
  color: var(--accent);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.14em;
}

.hero-copy h1 {
  margin: 16px 0 12px;
  font-size: 32px;
  line-height: 1.25;
  font-weight: 680;
  letter-spacing: -0.025em;
}

.hero-copy p {
  margin: 0;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.7;
}

.model-card {
  position: relative;
  width: 232px;
  height: 148px;
  flex: 0 0 auto;
  padding: 18px 20px;
  border: 1px solid rgba(150, 180, 255, 0.38);
  border-radius: 18px;
  background: linear-gradient(145deg, #2f55a6, #1b3167 60%, #152148);
  box-shadow: 0 26px 60px rgba(0, 0, 0, 0.5);
  transform: rotate(-5deg);
  overflow: hidden;
}

.model-card-glow {
  position: absolute;
  top: -70px;
  right: -40px;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  background: rgba(160, 195, 255, 0.3);
  filter: blur(26px);
}

.model-card-top {
  position: relative;
  color: #cbdcff;
  font-size: 11px;
  letter-spacing: 0.08em;
}

.model-card-title {
  position: relative;
  margin-top: 18px;
  color: #fff;
  font-size: 22px;
  font-weight: 720;
}

.model-card-foot {
  position: relative;
  margin-top: 14px;
  color: #a4bcef;
  font-size: 10.5px;
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-top: 48px;
}

.quick-card {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 10px;
  min-height: 92px;
  padding: 15px 16px;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--surface);
  text-align: left;
  cursor: pointer;
  transition: border-color 0.16s, background 0.16s, transform 0.16s;
}

.quick-card:hover {
  border-color: #46547a;
  background: var(--surface-2);
  transform: translateY(-2px);
}

.quick-index {
  color: var(--accent);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.quick-text {
  flex: 1;
  color: var(--text);
  font-size: 13px;
  line-height: 1.5;
}

.quick-card svg {
  width: 15px;
  height: 15px;
  color: var(--subtle);
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* Messages */
.row {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 26px;
}

.row.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 32px;
  height: 32px;
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  border-radius: 10px;
  font-size: 10.5px;
  font-weight: 700;
}

.avatar.user {
  background: #32343c;
  color: #e2e4eb;
}

.avatar.assistant {
  background: var(--accent-soft);
  color: #a9c4ff;
}

.bubble {
  max-width: min(74%, 700px);
  padding: 12px 15px 14px;
  border: 1px solid var(--border-soft);
  border-radius: 14px;
  background: var(--surface);
}

.row.user .bubble {
  background: #24252c;
}

.message-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 7px;
  color: var(--subtle);
  font-size: 11px;
}

.message-meta span {
  color: var(--muted);
  font-weight: 600;
}

.message-content {
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.78;
  font-size: 14px;
  color: #e1e3ea;
}

.typing {
  display: flex;
  gap: 5px;
  height: 22px;
  align-items: center;
}

.typing span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #7d808b;
  animation: blink 1.2s infinite ease-in-out;
}

.typing span:nth-child(2) {
  animation-delay: 0.16s;
}

.typing span:nth-child(3) {
  animation-delay: 0.32s;
}

@keyframes blink {
  0%,
  60%,
  100% {
    opacity: 0.28;
    transform: translateY(0);
  }
  30% {
    opacity: 1;
    transform: translateY(-2px);
  }
}

/* Composer */
.composer-area {
  flex: 0 0 auto;
  padding: 14px 48px 18px;
}

.composer-inner {
  width: min(100%, 880px);
  margin: 0 auto;
}

.error-bar {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 10px;
  padding: 9px 12px;
  border: 1px solid rgba(248, 113, 113, 0.35);
  border-radius: 10px;
  background: rgba(127, 29, 29, 0.28);
  color: #fca5a5;
  font-size: 12px;
}

.error-icon {
  width: 16px;
  height: 16px;
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: #ef4444;
  color: #fff;
  font-size: 11px;
  font-weight: 700;
}

.error-bar span:nth-child(2) {
  flex: 1;
}

.error-bar button {
  border: 0;
  background: transparent;
  color: #fca5a5;
  font-size: 17px;
  cursor: pointer;
}

.composer {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 11px 13px;
  border: 1px solid var(--border);
  border-radius: 17px;
  background: var(--surface);
  box-shadow: var(--shadow);
  transition: border-color 0.16s;
}

.composer:focus-within {
  border-color: #46547a;
}

.plus-button {
  width: 32px;
  height: 32px;
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  border-radius: 9px;
  color: var(--muted);
}

.plus-button:hover {
  background: var(--surface-2);
  color: var(--text);
}

.composer textarea {
  flex: 1;
  min-height: 34px;
  max-height: 168px;
  padding: 6px 2px;
  border: 0;
  outline: none;
  resize: none;
  line-height: 1.6;
  font-size: 14px;
  color: var(--text);
  background: transparent;
}

.composer textarea::placeholder {
  color: var(--subtle);
}

.composer textarea:disabled {
  cursor: not-allowed;
}

.composer-tools {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 0 0 auto;
}

.mode-pill {
  padding: 5px 11px;
  border-radius: 999px;
  background: var(--surface-2);
  color: var(--muted);
  font-size: 11px;
}

.mode-pill.active {
  background: var(--accent-soft);
  color: #a9c4ff;
}

.model-mini {
  color: var(--subtle);
  font-size: 11px;
}

.send-button {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border: 0;
  border-radius: 50%;
  background: #3d4657;
  color: #c8cdd8;
  cursor: pointer;
  transition: background 0.16s, transform 0.16s;
}

.send-button:hover:not(:disabled) {
  background: var(--accent);
  color: #fff;
}

.send-button:active:not(:disabled) {
  transform: scale(0.96);
}

.send-button:disabled {
  cursor: not-allowed;
}

.send-button svg {
  width: 18px;
  height: 18px;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.composer-hint {
  display: flex;
  justify-content: space-between;
  margin-top: 9px;
  padding: 0 4px;
  color: var(--subtle);
  font-size: 10.5px;
}

@media (max-width: 900px) {
  .sidebar {
    display: none;
  }

  .workspace-header {
    padding: 0 20px;
  }

  .chat-area {
    padding: 28px 20px;
  }

  .composer-area {
    padding: 12px 20px 16px;
  }

  .hero-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 28px;
  }

  .model-card {
    transform: none;
  }

  .quick-grid {
    grid-template-columns: 1fr;
    margin-top: 32px;
  }

  .composer-tools .mode-pill,
  .composer-tools .model-mini,
  .composer-hint span:last-child {
    display: none;
  }
}
</style>
