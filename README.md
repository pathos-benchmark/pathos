# PATHOS

This repository holds the materials released with the paper "PATHOS: Evaluating Emotional Narration in LLM-Generated Long-Form News", a benchmark of emotional narration in long-form news written by large language models. It contains the 1,080 generated articles and the structured factual inputs they were written from, every prompt used in the study, the per-rater and consensus scores of both measurement tracks, the API call ledgers, the analysis code, and the scripts that produce the statistics and tables reported in the paper.

The paper is available at https://arxiv.org/abs/2612.10880, and the project page is at https://pathos-benchmark.github.io/. The generated articles, the structured extractions and the consensus scores of both tracks are also available as tables at https://huggingface.co/datasets/pathos-benchmark/pathos.

The 90 human reference articles are not included. Their publishers hold the copyright, so the repository contains an article manifest with identifiers, outlets, URLs, publication dates, topics and word counts, together with the boundaries and SHA-256 hashes of every scored segment. A reader with lawful access to an article can rebuild the segments and check them against the hashes. The offline analyses read retained numerical scores and do not require the reference texts, except for the text-dependent checks identified below.

`CHECKSUMS.csv` records each file's size, SHA-256 digest and part of the repository in the `package` column: `data`, `software` or `ledgers`.

## Layout

| Path | Contents |
| --- | --- |
| `data/generations/` | The 1,080 generated articles cover six models, two input conditions and 90 reference events. They are research outputs, and none is an authentic news report. |
| `data/extractions/` | The inputs comprise 90 Event Skeletons and 90 Shared Information Packages in JSON. The format templates are in `docs/`. |
| `data/human_articles/sources.csv` | The manifest identifies the 90 human reference articles. The paths under `data/human_articles/texts/` identify texts that are not included. |
| `data/segments/segment_boundaries_K8.csv` | The table records 9,360 segment boundaries for all 1,170 articles, with a hash and word count per segment and no text. |
| `data/distance_evaluation/article_manifest.csv`, `data/topic_codes.json` | These files contain the 1,170-article manifest and topic-code definitions. |
| `prompts/` | The templates cover corpus cleaning, extraction, extraction assessment, generation, VAD and Ekman-7 rating, the distance questionnaire and the generation-quality audit. |
| `results/emotion_dynamics/` | The results include per-rater and consensus segment scores, BERT outputs, reliability diagnostics, article-level metrics and condition comparisons. K=8 uses three raters; K=16 is the two-rater robustness subset described in the paper. |
| `results/distance_evaluation/` | The results include item scores from all three runs, item medians, dimension scores, final article scores, comparisons, call logs and per-item rationales. |
| `results/generation_evaluation/` | The files contain per-article judgments, aggregates, the call ledger and request-free attempt records. The fabrication audit covers all six models, while the information-usage, quotation and lead audits cover two models. |
| `results/extraction_review/`, `results/corpus_cleaning/` | These directories hold extraction-assessment scores and adjudication notes, and the corpus-cleaning change log. |
| `results/robustness/` | The results cover outlet, reference-length, same-event, quotation, rater-ranking, skeleton-leakage, thinking-level, repeated-generation and prompt-variant analyses, together with generation and scoring compliance. |
| `results/robustness/paired_tests/`, `paired_by_outlet/`, `same_event_paired/` | The analyses pair observations by reference article for the full corpus, outlet subsets and same-event sensitivity check. These directories are all under `results/robustness/`. |
| `results/robustness/cross_track_fdr/`, `emotion_metric_checks/`, `rater_family_exclusion/` | These analyses assess the cross-track test family, alternative emotion metrics and raters outside the generation model's family. These directories are all under `results/robustness/`. |
| `results/robustness/human_validation_clustered/`, `human_validation_annotator_groups/` | These analyses use clustered resampling and participant groups to assess the human-validation results. Both directories are under `results/robustness/`. |
| `results/robustness/input_length/`, `quotation_sensitivity/`, `reference_overlap/`, `skeleton_content_position/`, `representative_case/` | These results describe input length, quotation exclusions, reference overlap, skeleton content position and the illustrative case. These directories are all under `results/robustness/`. |
| `results/robustness/compute_footprint/` | The released resource summaries contain `stage_resources.csv` and `model_sizes.csv`. |
| `scripts/collection/`, `scripts/extraction/` | The scripts collect candidate articles and extract Event Skeletons and Shared Information Packages. |
| `scripts/robustness/`, `scripts/generation_evaluation/` | The scripts implement the offline sensitivity analyses and generation-quality assessment described below. |
| `scripts/` | The remaining code implements generation, scoring and analysis. |
| `paper_tables/` | The directory contains intermediate statistics, table-generation scripts, table inputs and the 55 tables of the paper. |
| `human_validation/` | The files contain annotation instructions, task mapping and allocation, de-identified responses from seven annotators, recomputed statistics and the recomputation script. The directory's README documents these files. |
| `docs/` | The documents describe the extraction formats, emotion-dynamics pipeline, call ledgers and inputs to the offline analyses. |

## Checking the files

`CHECKSUMS.csv` lists the SHA-256 digest and byte size of every released file apart from itself. The `package` column identifies the file's part of the repository. Run `python3 verify_files.py` from this directory to verify the listed files with the Python standard library. The output gives the number of matching files in each part and identifies any missing or changed files.

## Human article texts

`data/human_articles/sources.csv` gives the identifiers, public source URLs, publication dates, topics, outlets and word counts of the 90 human references. The corresponding paths under `data/human_articles/texts/` identify files that are not distributed. Text-dependent preprocessing requires lawfully obtained copies at those paths. A collected copy can differ from the scored text because of publisher changes or preprocessing, so the supplied scores are the reference for reproducing the reported analyses.

`data/segments/segment_boundaries_K8.csv` makes the scored segments verifiable without distributing their texts. Offsets are zero-based Unicode character indices with an exclusive end, relative to the UTF-8 source text decoded without newline conversion. `segment_sha256` hashes the original slice including internal whitespace, and `word_count` is the spaCy word count used in the study. The 720 human segment hashes identify the cleaned reference segments.

The BERT and rater segment files provide numerical outputs without publisher text. `results/emotion_dynamics/bert_inference/K8_human_corpus/emotion_dynamics_segment_level_K8.csv` holds the 720 human-reference rows. In `results/extraction_review/adjudication_notes/`, source-quotation fields contain a hash of the quoted passage. The structured extractions and some quality judgments contain short quotations. Publishers retain their rights in the articles and in quoted material, and this repository grants no license to redistribute them.

## Environment

The analyses use Python 3.9.6, NumPy 2.0.2, pandas 2.3.3 and SciPy 1.13.1. Install the offline dependencies from `requirements.txt`:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`requirements_lock.txt` pins the full environment, including the provider clients (`openai`, `anthropic`, `google-cloud-aiplatform`, `google-genai`), `requests` for collection, and the local inference stack (`spacy`, `transformers`, `torch`, with the wheel URL of `en_core_web_sm` 3.8.0). The full environment is needed for collection, model calls or local BERT inference. No credentials, model weights or virtual environments are included.

## Reproducing the analyses

The offline commands read saved scores and make no model calls. `docs/required_inputs.json` identifies their inputs. Work in a disposable copy of the repository because some commands write derived files under `results/` or `paper_tables/`.

```sh
# Compute the three-rater K=8 consensus, agreement and article-level entropy.
python3 -B scripts/emotion_dynamics/llm_judge/compute_consensus_K8.py
python3 -B scripts/emotion_dynamics/llm_judge/compute_irr_K8.py
python3 -B scripts/emotion_dynamics/llm_judge/by_source_headline.py

# Export condition-scoped comparisons.
python3 -B scripts/emotion_dynamics/cross_condition_analysis/export_condition_comparisons.py --output-dir reproduced/emotion_comparisons
python3 -B scripts/distance_evaluation/export_condition_comparisons.py

# Summarize both tracks and compare BERT and LLM scores.
python3 -B scripts/cross_track_reports/generate_reports.py
python3 -B scripts/emotion_dynamics/llm_judge/cross_method_robustness.py

# Analyze reference length and repeated generation.
python3 -B scripts/robustness/reference_length_check.py --output-dir reproduced/reference_length
python3 -B scripts/robustness/generation_stability_analysis.py

# Aggregate the two-model generation-quality judgments.
python3 -B scripts/generation_evaluation/module3_aggregate.py
```

The rater-ranking analysis has four stages that use the same output directory:

```sh
python3 -B scripts/robustness/judge_ranking.py --step distributions --output-dir reproduced/judge_ranking
python3 -B scripts/robustness/judge_ranking.py --step correlations --output-dir reproduced/judge_ranking
python3 -B scripts/robustness/judge_ranking.py --step own-ranks --output-dir reproduced/judge_ranking
python3 -B scripts/robustness/judge_ranking.py --step dimension-intervals --output-dir reproduced/judge_ranking
```

The following commands reproduce the reference-paired tests and sensitivity analyses in separate output directories:

```sh
python3 -B scripts/robustness/paired_tests.py --output-dir reproduced/paired_tests
python3 -B scripts/robustness/paired_by_outlet.py --output-dir reproduced/paired_by_outlet
python3 -B scripts/robustness/same_event_paired.py --output-dir reproduced/same_event_paired
python3 -B scripts/robustness/cross_track_fdr.py --output-dir reproduced/cross_track_fdr
python3 -B scripts/robustness/emotion_metric_checks.py --output-dir reproduced/emotion_metric_checks
python3 -B scripts/robustness/rater_family_exclusion.py --output-dir reproduced/rater_family_exclusion
python3 -B scripts/robustness/human_validation_clustered.py --output-dir reproduced/human_validation_clustered
python3 -B scripts/robustness/human_validation_annotator_groups.py --output-dir reproduced/human_validation_annotator_groups
python3 -B scripts/robustness/input_length_check.py --output-dir reproduced/input_length
python3 -B scripts/robustness/quotation_sensitivity.py --output-dir reproduced/quotation_sensitivity
python3 -B scripts/robustness/representative_case_selection.py --output-dir reproduced/representative_case
```

`reference_overlap.py` and `skeleton_content_position.py` require the human reference texts and are not part of the offline commands for the distributed files. Collection, extraction and model-assessment commands require source access or model endpoints and are also outside this offline workflow. The compute-footprint summaries are distributed as data; their generator and its external working inputs are not included.

The emotion-dynamics condition-comparison export covers ten metrics, with separate 60-test metric and 42-test category families. The paper's headline table selects seven metrics and uses the reference-paired results. The standalone `significance_analysis.py` helpers also report pooled analyses, while the condition-scoped exports keep SO and SIP results distinct. Sample sizes, test families, effect-size definitions and bootstrap settings are recorded with each analysis.

## Reproducing the tables

`paper_tables/compute_stats.py` computes the intermediate statistics in `paper_tables/stats.json`: descriptive means, within-model SIP comparisons, cross-track summaries, case studies, agreement statistics, self-bias results and unpaired comparison diagnostics. Reference-paired inference and supplementary sensitivity analyses come from the saved files under `results/robustness/`, which the corresponding table generators read directly. `paper_tables/scripts/make_tables.py` generates the 55 tables of the paper in CSV, Markdown and LaTeX. The generators read both these intermediate statistics and the released analysis results; `stats.json` is not the sole source of all table values. The commands make no model calls and use NumPy, pandas, SciPy and python-dateutil.

```sh
python3 -B paper_tables/compute_stats.py
PATHOS_TABLES_OUT=paper_tables/regenerated python3 -B paper_tables/scripts/make_tables.py
```

The second command writes tables and a provenance record to `paper_tables/regenerated/`, leaving `paper_tables/tables/` intact. Table entry names can select a subset:

```sh
PATHOS_TABLES_OUT=paper_tables/regenerated python3 -B paper_tables/scripts/make_tables.py tabM1 tabF4_judgerank tabC1_segmentation_example
```

Numerical tables read the saved scores and analyses. Design, configuration and release tables also contain fixed information in the generator scripts. Table B2 reads generated articles for word counts. Table C1 reads the eight segments of the Sonnet 4.6 skeleton-plus-SIP article `DAA_007` from `paper_tables/inputs/segment_texts_C1.jsonl`; this input contains no human reference text. Tables E2 and E3 read `human_validation/recomputed/`, whose statistics are reproduced by `human_validation/recompute_validation_stats.py`. Table F4 uses the renderer in `scripts/robustness/make_table_f4.py`, and Table F6 uses the rendering helper in `scripts/robustness/gemini_thinking_analysis.py`. `scripts/robustness/bert_per_classifier.py` is not part of table generation and calls Git when run directly. The table provenance records repository-relative source paths and fingerprints; generation timestamps vary between executions.

## Code

The eight files under `scripts/collection/` collect candidate articles from AP, BBC, The Guardian and Reuters: `ap_collect.py`, `bbc_collect.py`, `guardian_collect.py`, `reuters_collect.py`, `init_candidate_pool.py`, `run_ap_topic_batch.py`, `run_bbc_topic_batch.py` and `run_reuters_topic_batch.py`. The collectors require source access and `requests`; the Guardian collector reads `GUARDIAN_API_KEY`. They write candidate metadata and text under `data/candidates/` and `data/fulltexts/`. Their `--help` options describe the collection arguments, except that `init_candidate_pool.py` directly initializes the candidate CSV header. Collection is not part of the offline reproduction workflow.

`scripts/extraction/extract_article.py` produces Event Skeletons and Shared Information Packages with GPT-5.4 when invoked with the following provider and model options. The command requires `OPENAI_API_KEY` and a lawfully obtained reference text at the path identified in `data/human_articles/sources.csv`.

```sh
python3 -B scripts/extraction/extract_article.py --article POL_001 --provider openai --model gpt-5.4
```

Use `--batch-all` in place of `--article POL_001` for all 90 articles, or add `--dry-run` to inspect the inputs without making model calls. Extraction requires the reference texts and is not part of offline reproduction from the distributed files.

`scripts/emotion_dynamics/core/structural_metrics.py` implements the emotional-trajectory metrics. `core/segment.py` and `llm_judge/utils/segmentation.py` implement sentence-aware segmentation, `core/classify_emotions.py` runs the two GoEmotions classifiers, and `core/run_pipeline.py --help` documents the text-to-BERT-score runner. Model checkpoints are downloaded only when inference is requested.

`scripts/emotion_dynamics/llm_judge/run_judges_K8.py` scores segments with GPT-5.4 and Sonnet 4.6, and `deepseek_v4_experiment.py` scores them with DeepSeek V4 Pro. The `utils/` directory contains provider wrappers, segmentation, JSON validation and ledger code. The prompts and their hashes are under `prompts/emotion_dynamics/`. The code and filenames use "judge" for what the paper calls an LLM rater.

`scripts/distance_evaluation/judge_lib.py` contains the GPT and Sonnet questionnaire call and parsing functions. `run_deepseek_v4_distance.py --help` documents the DeepSeek runner. The included distance-scoring scheduler, `scripts/distance_evaluation/run_full.py`, reads the adjacent `run_config.json` to score human and generated article batches with GPT-5.4 and Sonnet 4.6; it requires article texts and model API credentials and is outside the offline reproduction workflow. The per-run item scores, medians and dimension scores are in `results/distance_evaluation/scores/`.

`scripts/generation/run_generation.py` builds SO and SIP prompts and calls the five models handled by the main runner. The included Qwen batch script, `scripts/generation/run_qwen_generation.py`, generates the 180 SO/SIP articles; it requires `event_skeleton.json` and `shared_information_package.json` under `data/extractions_final/<article_id>/`, a repository-root `.env` file and `DASHSCOPE_API_KEY` for model calls, so it is outside the offline reproduction workflow. The articles from all six models and the complete generation prompts are included. The following command prints a prompt without contacting a model endpoint:

```sh
python3 -B scripts/generation/run_generation.py --article HEA_001 --model gpt-5.4 --dry-run
```

`scripts/generation_evaluation/module3_aggregate.py` summarizes the GPT-5.4 and Gemini 3.1 Pro generation-quality judgments and writes their agreement summary. Run it only in a disposable copy because its two-model agreement output replaces `irr_summary.csv` there. `judge_harness.py` requires reference texts and model endpoints and is outside the offline reproduction workflow. The six-model fabrication audit results are distributed as data; the orchestration script requires external working inputs and is not included.

Model calls require credentials and access to the requested endpoints, whose behavior can differ from the evaluation dates. Generation reads `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` or `DEEPSEEK_API_KEY`; Gemini uses Vertex AI authentication and `VERTEX_PROJECT_ID`. Segment scoring reads `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` and `DEEPSEEK_API_KEY`. A full K=8 scoring run needs the human texts under `data/human_articles/texts/`. `llm_judge/build_segment_corpus.py` rebuilds the segment corpus and checks its human word counts against the released BERT CSV. The GPT and Sonnet scorer and parser produce parsed scores, and the DeepSeek `run` and `parse` stages write to its experiment directory. The parsed K=8 files belong in `results/emotion_dynamics/llm_judge/` before the three-rater consensus is computed.

`scripts/build_hf_dataset.py --out DIR` writes the five tables of the Hugging Face dataset from the files in this repository, using only the Python standard library: the generated articles, the reference manifest, the extractions, the distance scores and the segment-level emotion scores.

## Changes made for release

The texts of the human reference articles are not included, and longer passages from them are withheld wherever they occurred in derived files. Where a judgment, a review table or an overlap table quoted 25 or more consecutive words of a reference article that are not part of the released Event Skeletons and Shared Information Packages, the passage is replaced by a marker of the form `[reference text withheld: N words, sha256 <digest>]`, where the digest is the SHA-256 of the UTF-8 passage. The saved records of unsuccessful calls keep their call information and input hashes and omit the request body, and the raw model responses of the generation-quality audit, which repeat the request, are not included. The generated articles are released unchanged.

The prompt templates and scoring configurations retain their study contents. The released code uses the repository's directory structure: generation-quality aggregation reads `per_article_judgments/` and writes to `aggregates/`; human-validation analyses read the inputs under `human_validation/`; the human segment word-count check uses the numerical BERT CSV; and the GPT and Sonnet parser reads the scorer's `_runtime/logs/` ledger. Credentials are read from environment variables without exposing credential prefixes. BERT inference dependencies load when inference starts. The distance helper reads `run_config.json` from the same directory, and repeated-generation provenance identifies the included metric implementations. Statistical formulas, prompt wording, sampling constants and model identifiers are preserved. The stage-resources table omits the `sources` column that points to working files outside this repository. Paths beginning with `archive_early/` or `archive_working/` refer to the authors' working archives outside this repository.

## Ledgers

The repository includes the API call ledgers of both tracks, request-free attempt records, distance-track item rationales and the generation and scoring compliance record. `results/distance_evaluation/distance_rationales.csv` contains 126,360 rows. The generation-quality ledger contains 1,735 records, and its attempt archive contains 46 JSON files. These files document retained call evidence rather than every request to a provider. `docs/ledgers.md` describes their record counts, fields and joins to score tables.

## Human validation

`human_validation/` contains English and Chinese annotation instructions, task mapping, expectations, allocation and de-identified responses from seven annotators identified as P01–P07. The data comprise 448 completed participant-task submissions and 1,572 individual judgment records, without participant identities, timestamps or interface-display logs. `recompute_validation_stats.py` reproduces the two CSV files in `human_validation/recomputed/` from four released CSV inputs. The directory's README documents the fields, mapping conventions and command. The clustered and annotator-group analyses under `scripts/robustness/` use these same released inputs.

## Quotations in the generated articles

Many generated articles, especially under Skeleton-Only, attribute quoted wording to real, named people. Unless a quotation also appears in the reference article, it was written by the model and must not be treated or circulated as a statement by that person. The fabrication audit under `results/generation_evaluation/` records these quotations for all six models.

## Citation

```bibtex
@article{wei2026pathos,
  title   = {PATHOS: Evaluating Emotional Narration in LLM-Generated Long-Form News},
  author  = {Wei, Yushan and Chen, Yimeng and Huang, Jen-tse and Schmidhuber, J{\"u}rgen},
  journal = {arXiv preprint arXiv:2612.10880},
  year    = {2026}
}
```

## Licenses

The code is released under the MIT License (`LICENSE`). Author-produced generated articles, structured extractions, scores, statistical results and annotation materials are released under CC BY 4.0 (`LICENSE_DATA.md`). That file defines the license's scope, the exclusion of third-party material and the takedown provision: any record derived from a human article is removed at its publisher's request. Generated articles are research outputs and must not be presented as authentic news.
