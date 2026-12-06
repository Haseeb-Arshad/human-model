# Inkling Modal assistant

This is the v4 desktop client and private Modal deployment for two Inkling-2-Mini LoRA adapters. The client is designed for ordinary writing and conversation as well as tweets. The repository contains code, not the private training corpora, adapters or conversation history.

## How it works

- `inkling_v4.py` defines a private Modal class. It loads the quantized base model and one adapter at a time, caches public base-model files in a private Modal volume, and scales to zero when unused.
- `inkling_gui_v4.pyw` is a Windows Tkinter client. It records drafts, prompts and responses locally and offers a conversation-history sidebar and an optional Detailed reply control.
- `pdf_retrieval_v3.py` extracts text locally and chooses page-labelled passages. Only selected passages and the conversation needed for a request are sent to Modal. A broad overview is based on a sample, not guaranteed whole-document coverage. Image-only pages need OCR.
- `conversation_store.py` atomically saves local JSON conversation files. These files are plaintext; protect the computer and do not commit them.
- `upload_adapters.py` uploads each adapter to a private volume in small pieces. It skips a remote piece if its size matches, so verify the source files and destination before relying on the upload.

## Run on the existing setup

The original Windows setup uses Python 3.13, Tkinter, `modal` and `pypdf` in `inkling-modal/.venv313`. Authenticate the Modal CLI to the workspace containing the deployed `inkling-private-assistant-v4` app, its private adapter volume and the base-model cache. Then run:

```powershell
cd inkling-modal
py -3.13 -m venv .venv313
.\.venv313\Scripts\python.exe -m pip install modal pypdf
.\.venv313\Scripts\python.exe -m modal setup
& ".\Open Inkling Assistant v4.bat"
```

The existing deployment must already be available to the authenticated Modal workspace. A fresh workspace additionally needs both adapter files in a private volume with the exact structure expected by `inkling_v4.py`; the repository cannot recreate those weights. The existing upload helper expects `../inkling-zero-gpu-studio/book.safetensors` and `tweet.safetensors` and may use network and storage resources. Preserve and verify independent backups before attempting a migration.

## Local checks

```powershell
cd inkling-modal
.\.venv313\Scripts\python.exe -m unittest test_pdf_retrieval test_conversation_store
```

`make_test_pdf.py` can generate a small synthetic PDF if `reportlab` is installed. Generated PDFs and evaluation artifacts remain local and are ignored by Git.

## Limits and costs

The model has a 4,096-token context and can omit older messages when they do not fit. The client reports omissions and flags responses that reach the output limit. It returns whole responses rather than streaming, and it does not provide speech.

The deployment requests an L40S GPU, four CPU cores and 32 GiB of memory, with at most one worker and no minimum number of workers. It keeps a worker warm for up to 60 seconds after use, which can consume credits while idle. Check current Modal rates, available credits, usage limits, storage and network allowances before running. A workspace spend limit does not necessarily cap volume-storage charges; there is no guarantee of zero cost merely because the app scales to zero.

See [TRAINING.md](TRAINING.md) for training provenance and [RESULTS.md](RESULTS.md) for test findings and limitations.
