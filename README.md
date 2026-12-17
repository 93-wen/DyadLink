# DyadLink 伴知 — Hackbridge × neXus AI Hackathon 2027 Submission

![DyadLink cover](static/welcome.jpg)

> **An AI companion who keeps lonely elders company — and, with their informed
> consent, turns everyday conversation into structured observation notes that
> families and clinicians can actually use.**

**Live demo: [dyadlink.streamlit.app](https://dyadlink.streamlit.app)** ·
Repo: this repository · Track: Voice & Multimodal (provisional)

---

## Why this project exists: a published research finding

This is not a hackathon-weekend idea in search of a problem. It is the
engineering answer to a peer-reviewable finding by our team:

- Working with **ADNI** — the largest public Alzheimer's cohort — we modelled
  cognitive-decline prediction and found something counter-intuitive: **the
  mere availability of an informant** (someone who can answer "how is she
  lately?") improved model discrimination **about twice as much as the
  informant's actual ECog questionnaire scores** (C-index **+0.052 vs +0.026**).
- And **roughly 1 in 4 participants had no informant at all**. They are not
  lower-risk — they are invisible to the entire assessment pipeline.
- Preprint: *doi:10.21203/rs.3.rs-10884877/v3*

The paper could only point at the hole. **DyadLink is an attempt to fill it:
if no human informant exists, a transparent AI companion can be one — with
the elder's knowledge and consent, never covertly.**

The deeper motivation is a dilemma every family with an ageing parent knows:
the earliest signs of cognitive decline — word-finding pauses, repeated
questions, muddled plans, hesitation with money — appear first in everyday
conversation, but children live far away and don't know how to watch for
them; clinic questionnaires are one-shot, intimidating and distorted by
nerves; and some "cognitive test" products sneak scoring into games and chat,
which manufactures anxiety and destroys trust. Our answer: **build a
companion elders genuinely want to talk to, then put the observation plainly
on the table.** The elder knows they are observed, knows where the data
goes, and can leave and delete everything at any time.

## What it is

Three layers, deliberately separated:

| Layer | Who it serves | What it does |
| --- | --- | --- |
| **Companion** | The elder | A patient conversational partner (小伴, "Xiaoban") for daily-life topics: video/voice calls with a 3D lip-synced avatar, typed chat *and* one-tap voice messages, proactive greetings, crisis-aware responses. Short sentences, one question per turn, large type, big buttons — zero learning cost. |
| **Observation** | The data | Speech acoustics (pause rate, pitch variability, speech rate), typed-language features, optional on-device camera cues (~30 aggregate metrics). Everything is compared against the user's **own longitudinal baseline** (EWMA z-scores, gated until enough samples) — never population thresholds, never diagnoses. |
| **Informant output** | Family / clinicians | Plain-language observation notes with **evidence chains** (direct quotes + occurrence counts, so a single remark never reads as a trend), family-facing reports, trend charts, history export — all explicitly refusing diagnostic language. |

## Feature tour

### Talking to 小伴

- **Video / voice calls that feel like a phone call, not a chatbot.** A 3D
  VRM companion picks up, greets first, lip-syncs her spoken replies, nods
  while you talk, mirrors your smile, and can be interrupted mid-sentence
  (barge-in VAD). Fully localized UI in 繁中/简中/English.
- **Explicit start, always.** Opening the panel shows a standby screen with
  a start button — camera and microphone never activate without a deliberate
  tap. The LIVE indicator honestly shows 待机 · 未采集 until capture runs.
- **Voice messages in plain chat.** Tap the mic in the chat box and speak —
  no camera, no call screen. Transcription, vocal biomarkers and the full
  guard pipeline apply exactly as for typed text.
- **Every reply can be read aloud** (Microsoft neural TTS), with an autoplay
  toggle, per-message replay buttons, and a **slower-speech setting that is
  ON by default** — this product is for older ears.
- **Four locales** — Cantonese/Traditional, Simplified Mandarin, Taiwan
  Mandarin and English — with per-locale crisis resources (Hong Kong,
  Taiwan and mainland hotlines differ and are all shown to Traditional
  users).

### Privacy that is engineered, not promised

- **On-device speech recognition.** The browser can transcribe utterances
  locally via sherpa-onnx WASM + the Dolphin multilingual model (Mandarin,
  Cantonese, 38 Eastern languages). Once ready, only *text* crosses the
  network — the recording never leaves the device. Measured: character-
  perfect Mandarin and Cantonese on clean speech, ~0.15× realtime.
- **On-device vision.** MediaPipe face analysis runs in the browser; only
  ~30 aggregate numbers per observation leave. The vendored model + wasm
  load from our own static assets — no CDN dependency, no googleapis.com
  (which matters for mainland reachability).
- **On-device vocal biomarkers.** Pause and pitch features are computed in
  the browser by a JS port verified *numerically identical* to the
  server-side analyzer — the numbers can travel without the audio.
- **A live honesty chip.** The call UI shows the voice transcription path
  in real time — 云端 / downloading / 本机 — because the privacy posture
  genuinely changes mid-call and users deserve to see it.
- **Graceful everywhere.** Metered connections (`saveData`, 2G) and <4 GB
  devices skip the ~100 MB on-device model entirely — privacy must not cost
  vulnerable users money or a crashed tab. Server-side ASR covers every
  turn as the consented fallback.

### Honest consent and real control

- **Short, plain consent** — three bullet lines an 80-year-old can parse,
  checkboxes **defaulting to unchecked** (active consent), big touch-target
  cards, and a separate optional 镜头/麦克风 permission that gates every
  camera/mic entry point (verified: hero CTAs, the + menu and the dialog
  itself all refuse without it).
- **PII interception before send.** Phone numbers, emails, ID numbers,
  bank cards and addresses trigger a three-option dialog — send anyway /
  discard / edit — instead of a paragraph of fine print nobody reads.
- **Real deletion.** Individual history entries delete one at a time;
  "clear all" wipes messages, captures, feature samples, reports and notes
  in a two-step confirm — and every deletion actually persists (verified
  end-to-end).
- **Consent withdrawal wipes state** and the exit screen is not a dead
  end — there is a way back without re-agreeing blindly.

### Safety under the hood

- **Layered guard pipeline** before the LLM: crisis detection (direct *and*
  indirect expressions like "sleep and not wake up", with negation/quotation
  exemptions) → medical-emergency triage (chest pain, one-sided weakness →
  "call emergency services, don't wait") → deterministic scope guard →
  NVIDIA NIM semantic guard. All fail-open so users are never wrongly
  blocked.
- **Scope keeping without hostility.** Off-scope work requests (code,
  homework, prompt injection) are declined by 小伴 asking a gentle
  question — never a red error, never a fake user message.
- **Baseline honesty.** Trends compute only after ≥8 samples spanning ≥2h;
  the informant report requires ≥200 chars of the elder's own narrative —
  five "嗯"s cannot produce a "report".
- **SQLite persistence.** Token-keyed records in `BEGIN IMMEDIATE`
  transactions — concurrent writers cannot lose updates, crashes cannot
  truncate everyone's history, legacy data migrates transparently.
- **Budget and rate guards** with per-token `contextvars` isolation so a
  public demo cannot drain API keys and concurrent users cannot cross-bill.

### Elder-accessible by construction

- Consent page: ~55 characters of real content, 1.22rem body text, 3.4rem
  buttons.
- Homepage speaks elder language — no "MediaPipe", no "478-point mesh", no
  "VAD". Chips say 影像不离开这台设备 and 只记下变化，不下诊断.
- Font scaling (4 steps), high-contrast mode (charts included), mobile
  bottom-sheet analysis drawer that never swallows the hang-up button,
  reduced-motion support — all persisted per visitor.

## For judges: the 3-minute path

1. Open **[dyadlink.streamlit.app](https://dyadlink.streamlit.app)** — read
   the consent screen (three lines; the screen *is* the product philosophy).
2. Tap **让小伴看看你** — standby screen, press start, say something about
   your day. Watch the voice-path chip flip to 本机 once the on-device
   recognizer is warm.
3. Hang up, open the **给家人看的笔记 drawer**: observation entries with
   quoted evidence, your own baseline, the family-facing report.
4. Send yourself a voice message from the chat box; try a phone number to
   watch the PII dialog; delete a single history entry and refresh — it
   stays deleted.

Everything you see is a real cloud deployment. **86 automated tests** guard
the safety-critical paths.

## How it works

```
┌────────────┐   voice/video    ┌──────────────────────────────┐
│   Elder    │ ◄──────────────► │  Companion (DeepSeek + TTS)  │
└────────────┘                  │  3D VRM avatar, lip-synced   │
                                └───────────┬──────────────────┘
                                            │ utterances
                                ┌───────────▼──────────────────┐
                                │  On-device first:            │
                                │  ASR · vision · vocal feats  │
                                │  (server ASR = consented     │
                                │   fallback, text still wins) │
                                └───────────┬──────────────────┘
                                            │ numbers & text only
                                ┌───────────▼──────────────────┐
                                │  SQLite token store          │
                                │  + scope/crisis/medical/PII  │
                                │  + personal baseline (EWMA)  │
                                └───────────┬──────────────────┘
                                            │ observations, not verdicts
                                ┌───────────▼──────────────────┐
                                │  Family drawer & reports     │
                                │  (evidence: quotes + counts) │
                                └──────────────────────────────┘
```

## What is proven vs. experimental (honesty section)

- ✅ Conversation (typed + voice + call), consent & withdrawal flow,
  personal-baseline statistics, the full safety stack, per-message delete,
  PII interception, four-language UI — working and test-covered (86 tests).
- ✅ On-device ASR (Cantonese + Mandarin verified on real browser wasm),
  on-device vocal biomarkers (verified numerically identical to server),
  avatar pipeline with barge-in — implemented and verified.
- ⚠️ On-device ASR accuracy on *real* elderly voices (slower, softer,
  code-switched) — the architecture is proven; real-world accuracy needs
  field data, which is why the server ASR remains a seamless fallback.
- ⚠️ Baseline value depends on weeks of honest usage — the statistics are
  sound; the clinical utility needs longitudinal study.
- ❌ Not a diagnostic tool, not a risk predictor — by design, permanently.

## Prior-work disclosure

DyadLink v1 (UI/UX foundation, conversation engine) predates this hackathon;
v2 — the multimodal capture pipeline, personal-baseline statistics, safety
stack, on-device inference architecture and deployment hardening — is the
competition-period work. We disclose this split per the competition's
prior-work rules.

---

## 中文摘要

伴知 DyadLink 源于团队在 ADNI 队列的已发表研究发现：「有没有知情者」对认知
衰退预测的贡献是 ECog 量表分数的两倍（+0.052 vs +0.026），而约四分之一的
长者根本没有知情者。伴知让 AI 以**知情同意、完全透明**的方式成为那个
「知情者」：

- **陪伴先行**：小伴以视频/语音通话和打字/语音消息陪伴长者日常聊天，
  大字号、大按钮、默认慢速朗读，四语言界面。
- **隐私工程化**：语音识别、影像分析、声带特征全部可在浏览器端侧完成
  （粤语普通话实测准确），界面实时标注语音走云端还是本机；PII 发送前拦截。
- **观察而非诊断**：与个人纵向基线比较，输出带原话引用和次数的证据链
  观察笔记，供家属与医生参考；逐条删除、两步清空、撤回即抹除。
- **安全分层**：危机（含间接表达）、医疗急症、离题、PII 四道前置防线，
  86 项自动化测试护航。线上 demo：dyadlink.streamlit.app

---

*Built by the DyadLink team for Hackbridge × neXus AI Hackathon 2027.
Questions welcome — the demo is live and the code is in this repository.*
