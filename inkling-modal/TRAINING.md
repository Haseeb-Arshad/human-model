# Inkling training provenance

This is a reconstruction from saved artifacts, not a claim that every training run can be exactly reproduced. The private backup contains the notebooks, datasets, manifests, adapter weights, evaluation outputs, and selected supporting files; it must not be made public. The present repository contains serving code and summaries, not the private corpora or model weights.

## Models and environment

The two deployed adapters are separate LoRA fine-tunes of `unsloth/Inkling-2-Mini` loaded in 4-bit mode. The saved Kaggle notebook records two Tesla T4 GPUs. Its LoRA configuration uses rank 8, alpha 8, dropout 0, gradient checkpointing, and training of language, attention and expert/MLP parameters, with vision layers frozen. The recovered tweet adapter configuration is reconstructed from the working runtime, rather than the original Kaggle export. The model base and tokenizer are separate from adapter weights.

## Tweet adapter

The saved notebook loaded `writer_train_v5.jsonl`, converting each example into a system instruction, user spark, and target tweet. The training cell records 619 examples, a 1,024-token maximum, batch size 1, gradient accumulation 4, 30 steps, 5 warmup steps, learning rate 0.0002, 8-bit AdamW, weight decay 0.001, linear scheduler, and seed 3407. The notebook output reports 30 steps, a training loss of approximately 2.1325, and about 529.6 seconds. This is training loss, not a held-out quality score; that trainer had no evaluation dataset configured. The notebook reported saving the adapter to Kaggle working storage. A later recovery record states that weights were recovered separately, with 336 tensor values checked in the working runtime. The reconstructed configuration has not been verified as a standalone standard PEFT load.

The locally retained tweet data has train and evaluation files, but the exact Kaggle dataset revision and a cryptographic link between the notebook output and the subsequently recovered file are not established by the available records. Do not infer exact reproducibility from matching filenames alone.

## Book adapter

The preparation script extracted text from seven supplied book PDFs and *Peace on Earth*. Pages with fewer than 100 extracted characters were excluded; an OCR-derived page file was used for the scanned *Cannery Row*. The script split each document at 90% of its page count into training and validation pages and retained per-document page counts and SHA-256 hashes in a private manifest. PDF text extraction and OCR are imperfect.

The later, longer book experiment was recorded as balanced sampling from eight sources: 80 training chunks, with repetition for the shortest source, and 32 held-out chunks. It was not a complete pass through every page of every book. The saved results record the final longer adapter archive and a checksum match at the time. On 6 December 2026, the weight inside that local archive was verified to match the current deployed weight, SHA-256 `48b3c76d432e6abd9ea709c306e5e2b9ccd8ac326317d50aac00fd986ad6a294`. The exact later run's full trainer configuration, step count, optimizer state, dataset revision and complete training log are not established by the artifacts inspected here; they must be recovered before claiming a fully reproducible recipe or resumed optimizer state.

There is also an earlier 30-step book-resume script using 256-token chunks, 4-step gradient accumulation, 5 warmup steps, a 0.0002 learning rate and 8-bit AdamW. The notebook's initial single-book cell failed and the resume script is a separate saved instruction. Neither proves these settings were used for the later multi-book adapter. The saved earlier book adapter archive is a distinct checkpoint and should be retained separately from the deployed longer adapter.

## Evaluation and serving

The earlier tweet comparison and everyday-use tests are summarized in [RESULTS.md](RESULTS.md). Their limitations include approximate selection and logic judging, unmatched historical Opus prompting, small samples and no blind human ranking. PDF tests using *Peace on Earth* were not held out from book training. Raw results and private inputs are in the backup, not this repository.

The Modal v2, v3 and v4 revisions changed serving and the desktop application; they reused the same adapter weights and were not additional fine-tuning. A backup of adapter weights is not a full model: restoring inference also requires a compatible base model, tokenizer and runtime. A weights-only save cannot resume training with the original optimizer/scheduler state.

## Evidence retained privately

- Saved Kaggle notebook copies: model and tweet setup, executed outputs, and a failed initial book cell.
- Book preparation script, OCR output, page splits and source-file hash manifest.
- Tweet train/evaluation files and the recovered adapter configuration.
- Saved evaluation reports, machine-readable results and downloaded evaluation archives.
- Original PDFs and versioned app source snapshots, where present locally.

Dataset identifiers, original checkpoint archives and more detailed file inventory are in the private backup manifest. Presence of a notebook cell is not proof it completed; execution outputs or independent logs are needed for that claim.
