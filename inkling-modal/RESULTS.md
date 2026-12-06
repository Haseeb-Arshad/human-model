# Experiment notes and results

## Provenance

The book and tweet adapters were trained separately from different sources. The later book run used balanced samples from eight sources: 80 training chunks, with repetition for the shortest source, and 32 held-out chunks. It was not a full pass through every page of every book. The repository does not contain the datasets or adapter weights. [TRAINING.md](TRAINING.md) documents the available evidence and remaining gaps.

The v2, v3 and v4 Modal deployments are serving and interface revisions using the same saved adapters. They are not additional rounds of fine-tuning.

## Everyday-use checks

In a small five-turn desktop comparison, both adapters recalled the requested name, project and deadline, completed a short story, and answered a page-specific question about a 158-page PDF. The book-model email included an awkward instruction in its output; the tweet-model email followed that prompt more naturally. The PDF was part of the training material, so that question was not held out. Earlier messages were dropped for the PDF request to fit the available context.

In later v4 tests, both adapters passed four narrow checks each: short conversation recall, a question about an unseen synthetic PDF, longer-history recall and a question about the 158-page PDF. Both completed a creative-writing prompt and a detailed three-paragraph article. These are small checks, not general quality scores or a comprehensive benchmark. Raw prompts and results remain outside the public repository.

## Speed

One initial v3 run reported 102 seconds of container initialization while filling the cache; a later v4 run using the populated cache reported 42 seconds. The environments also differed, so the difference does not isolate caching. A few v4 generation samples were around 2.4–2.8 output tokens per second. Cold starts and answer lengths varied, and the client does not stream tokens.

## Previous tweet evaluation

An earlier multi-draft evaluation was an approximation of the public experiment: the original private engagement predictor was unavailable. Selected-draft means exclude prompts with no eligible candidate and should not be compared directly with one-draft means. The original Opus outputs used a different prompting setup from the newly generated adapter outputs. There was no blind human ranking in that run.

## Follow-up work

1. The independent private backup of the two adapters and available training/evaluation artifacts was uploaded with matching per-file SHA-256 checksums. Test a full download and restore on a drive with sufficient space.
2. Run a larger held-out evaluation with matched prompts and blind human review for naturalness, factual fidelity and long-form quality.
3. Measure repeated cold starts, warm latency and actual resource usage before claiming a reliable speedup or per-request cost.
4. Improve full-document coverage, scanned-PDF OCR and conversation-context handling without presenting sampled passages as an exhaustive summary.
