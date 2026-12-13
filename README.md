<!-- The animated images are self-hosted SVGs in assets/, built by scripts/build_assets.py.
     The snake is redrawn every day by .github/workflows/snake.yml. -->

<p align="center">
  <a href="https://satyam-tiwari.com">
    <img src="assets/header.svg" width="100%" alt="A terminal types whoami: Satyam Tiwari, Senior AI Research Engineer in Greater Tokyo. Focus: speech recognition, audio-visual ASR, LLM agents, RAG. Then it transcribes a meeting: a waveform becomes a spectrogram and a transcript.">
  </a>
</p>

<p align="center">
  <a href="https://satyam-tiwari.com"><img src="assets/links/portfolio.svg" height="34" alt="Portfolio: satyam-tiwari.com"></a>
  <a href="https://linkedin.com/in/satyam-tiwari-70210a22b"><img src="assets/links/linkedin.svg" height="34" alt="LinkedIn"></a>
  <a href="mailto:itssatyam.345@gmail.com"><img src="assets/links/email.svg" height="34" alt="Email"></a>
  <a href="https://x.com/_satyam_345"><img src="assets/links/x.svg" height="34" alt="X: @_satyam_345"></a>
  <a href="https://medium.com/@Itssatyam"><img src="assets/links/medium.svg" height="34" alt="Medium"></a>
</p>

<img src="assets/divider.svg" width="100%" alt="">

### `$ cat about.py`

```python
class SatyamTiwari:
    role      = "Senior AI Research Engineer"
    based_in  = "Greater Tokyo, Japan (open to India)"
    research  = "audio-visual target-speaker ASR for multi-party meetings"
    paper     = "in preparation"
    shipped   = ["an autonomous LLM agent for network-design review",
                 "offline RAG on air-gapped, CPU-only servers",
                 "medical document similarity search",
                 "real-time Japanese ASR / TTS"]
    languages = {"English": "business",
                 "日本語": "business (JLPT N2 level)",
                 "हिन्दी": "native"}

    def say_hi(self) -> str:
        return "Open to research roles in speech, multimodal and LLM systems."
```

### `$ cat stack.py`

<p align="center">
  <img src="assets/stack.svg" width="100%" alt="stack.py. Speech: NVIDIA NeMo, ESPnet, Lhotse, Whisper, AV-HuBERT, pyannote. Models: PyTorch, Lightning, Hugging Face, scikit-learn, TensorFlow. LLM: vLLM, LangChain, DSPy, RAG, agents, OpenAI, Claude, Gemini. Training: 8× NVIDIA H100, DDP, bf16. Evaluation: WER / cpWER, paired tests, bootstrap CIs, error analysis. Shipping: FastAPI, Django, Docker, Linux, AWS, Azure, Google Cloud.">
</p>

### `$ ls ~/projects`

| | Project | What it does | Built with |
|:-:|---|---|---|
| 🎙️ | **[Voice-Based Email](https://github.com/Sattusss/Voice-Based-email-for-Visually-Challenged-people)** | Compose, send and read email by voice alone, for visually impaired users: about 90% recognition accuracy, half the time per task | Django · SpeechRecognition · Gmail API |
| 📰 | **[Vaartaa](https://github.com/Sattusss/Vaartaa)** | A daily current-affairs engine for Indian government-exam aspirants | Django · React · PostgreSQL · Claude Haiku · Telegram bot |
| ✍️ | **[Blog Generator](https://github.com/Sattusss/Blog_Generation_System)** | A local LLM app that writes a post to a chosen topic, style and length | LLaMA 2 · LangChain · CTransformers · Streamlit |
| 🩺 | **[Multi-Disease Prediction](https://github.com/Sattusss/Multiple-Disease-Prediction-System)** | Risk prediction for heart disease, diabetes and Parkinson's | scikit-learn · Streamlit |
| 💬 | **[Gemini Pro Chatbot](https://github.com/Sattusss/Gemini_Pro_Chatbot)** | A chat app on Google's Gemini Pro | Gemini API · Streamlit |
| 😊 | **[Emotion Detection](https://github.com/Sattusss/Emotion_Detection)** | Emotion classification on about 16,000 face images, comparing four classical models | OpenCV · scikit-learn |

> [!NOTE]
> My professional work, audio-visual speech recognition research, an LLM agent, offline RAG, medical similarity search and real-time ASR / TTS, lives in private client repositories. The case studies are on **[satyam-tiwari.com](https://satyam-tiwari.com)**.

### `$ git log --graph`

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Sattusss/Sattusss/output/github-snake-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Sattusss/Sattusss/output/github-snake.svg">
  <img alt="My contribution graph, eaten by a snake" src="https://raw.githubusercontent.com/Sattusss/Sattusss/output/github-snake.svg" width="100%">
</picture>

<img src="assets/divider.svg" width="100%" alt="">

<p align="center"><sub>☕ fuelled by chai &nbsp;·&nbsp; 🔥 trained with PyTorch &nbsp;·&nbsp; 🗻 built in Greater Tokyo</sub></p>
