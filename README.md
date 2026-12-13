# Human Model

Experiments with fine-tuned language models, natural writing, evaluation and a private desktop assistant.

The current tracked implementation is the [Inkling Modal assistant](inkling-modal/README.md). It serves two separately trained LoRA adapters—a book-trained adapter and a tweet-trained adapter—on a private Modal worker. The Windows desktop interface supports general conversations, a detailed-reply option, local conversation history and questions over selected PDF passages.

The [results and limitations](inkling-modal/RESULTS.md) summarize the measured tests, and the [training provenance](inkling-modal/TRAINING.md) explains the recorded procedures and gaps. The current code changes serving and the interface; it does not retrain or change either adapter.

This repository intentionally excludes training books and tweets, adapter weights, local conversations, credentials, raw evaluation outputs and virtual environments. Those assets must be stored and backed up separately. A clone by itself does not include the trained models or provide a working Modal deployment.

The [private backup handoff](inkling-modal/BACKUP-HANDOFF.md) records the verified backup contents and the remaining full-restore check.
