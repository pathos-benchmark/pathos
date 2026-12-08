#!/usr/bin/env python3
"""Build the tables of the PATHOS dataset on Hugging Face from this repository.

Usage:
  python3 scripts/build_hf_dataset.py --out DIR [--release DIR]

--out      directory that receives the five JSON Lines files (created if missing; existing tables are replaced)
--release  root of the repository (default: the parent of scripts/)

Every value is read from the released files.  The script only joins them.

  generated_articles.jsonl       data/generations/<condition>/<model>/<reference_id>.txt
  reference_articles.jsonl       data/human_articles/sources.csv (the manifest; no article text)
  extractions.jsonl              data/extractions/event_skeletons/ and data/extractions/shared_information_packages/
  distance_scores.jsonl          results/distance_evaluation/scores/distance_scores_final.csv
  emotion_dynamics_scores.jsonl  results/emotion_dynamics/llm_judge/consensus_vad_K8.csv and consensus_ekman7_K8.csv,
                                 joined with data/segments/segment_boundaries_K8.csv

Identifiers.  article_id is <model>__<condition>__<reference_id> for a generated article and human__<reference_id>
for a reference article.  The distance-track files name DeepSeek-V3.2 "deepseekchat"; the tables use "deepseek",
the name of its folder under data/generations/, so that article_id is the same key in every table.  model and
condition are null for reference articles.

The script checks the row counts, that the keys of the tables agree, and that every released segment hash of a
generated article matches the text placed in the table.  Standard library only.
"""
import argparse, csv, hashlib, json, os, sys

MODELS = [('gpt54', 'GPT-5.4'), ('gemini31', 'Gemini 3.1 Pro'), ('deepseek', 'DeepSeek-V3.2'),
          ('sonnet46', 'Claude Sonnet 4.6'), ('opus47', 'Claude Opus 4.7'), ('qwen3max', 'Qwen3-Max')]
MODEL_NAME = dict(MODELS)
CONDITIONS = ['skeleton_only', 'skeleton_plus_sip']
DISTANCE_MODEL = {'deepseekchat': 'deepseek'}
VAD = ['valence', 'arousal', 'dominance', 'vad_disagreement']
EKMAN = ['anger', 'disgust', 'fear', 'joy', 'sadness', 'surprise', 'neutral', 'ekman7_disagreement']
N_REF, N_GEN, N_ART, K = 90, 1080, 1170, 8


def read_csv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def number(value, what):
    if value is None or value.strip() == '' or value.strip().lower() == 'nan':
        sys.exit(f'missing value: {what}')
    return float(value)


def write_jsonl(path, rows):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for row in rows:
            line = json.dumps(row, ensure_ascii=False, allow_nan=False)
            f.write(line.replace('\u2028', '\\u2028').replace('\u2029', '\\u2029') + '\n')


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description='Build the Hugging Face tables of PATHOS from the repository.')
    ap.add_argument('--out', required=True)
    ap.add_argument('--release', default=os.path.dirname(here))
    args = ap.parse_args()
    root = os.path.abspath(args.release)
    p = lambda *parts: os.path.join(root, *parts)

    topics = json.load(open(p('data', 'topic_codes.json'), encoding='utf-8'))['mapping']

    # reference articles: the manifest only
    references = []
    for r in read_csv(p('data', 'human_articles', 'sources.csv')):
        assert topics[r['topic_code']] == r['topic'], r['final_id']
        references.append({'reference_id': r['final_id'], 'topic_code': r['topic_code'], 'topic': r['topic'],
                           'outlet': r['outlet'], 'title': r['title'], 'url': r['url'],
                           'publication_date': r['publication_date'], 'word_count': int(r['word_count'])})
    ref_ids = [r['reference_id'] for r in references]
    ref_topic = {r['reference_id']: r['topic_code'] for r in references}
    assert len(ref_ids) == N_REF == len(set(ref_ids))

    # generated articles: the released text files, unchanged
    generated, text_of = [], {}
    for condition in CONDITIONS:
        for model, name in MODELS:
            folder = p('data', 'generations', condition, model)
            assert sorted(os.listdir(folder)) == sorted(i + '.txt' for i in ref_ids), folder
            for rid in ref_ids:
                text = open(os.path.join(folder, rid + '.txt'), encoding='utf-8', newline='').read()
                aid = f'{model}__{condition}__{rid}'
                text_of[aid] = text
                generated.append({'article_id': aid, 'reference_id': rid, 'model': model, 'model_name': name,
                                  'condition': condition, 'topic_code': ref_topic[rid], 'topic': topics[ref_topic[rid]],
                                  'text': text})
    assert len(generated) == N_GEN
    all_ids = set(text_of) | {'human__' + i for i in ref_ids}
    assert len(all_ids) == N_ART

    # extractions: both structured inputs of each reference article, as JSON strings
    extractions = []
    for rid in ref_ids:
        skeleton = json.load(open(p('data', 'extractions', 'event_skeletons', rid + '.json'), encoding='utf-8'))
        package = json.load(open(p('data', 'extractions', 'shared_information_packages', rid + '.json'), encoding='utf-8'))
        assert skeleton['event_id'] == rid == package['event_id'], rid
        extractions.append({'reference_id': rid, 'topic_code': ref_topic[rid],
                            'event_skeleton': json.dumps(skeleton, ensure_ascii=False),
                            'shared_information_package': json.dumps(package, ensure_ascii=False)})

    # distance track: one row per article
    distance = []
    rows = read_csv(p('results', 'distance_evaluation', 'scores', 'distance_scores_final.csv'))
    meta = ['article_id', 'event_id', 'source', 'model', 'condition', 'topic']
    score_cols = [c for c in rows[0] if c not in meta]
    assert len(score_cols) == 32, score_cols
    for r in rows:
        human = r['source'] == 'human'
        model = None if human else DISTANCE_MODEL.get(r['model'], r['model'])
        condition = None if human else r['condition']
        aid = 'human__' + r['event_id'] if human else f"{model}__{condition}__{r['event_id']}"
        assert aid in all_ids and ref_topic[r['event_id']] == r['topic'], r['article_id']
        assert human == (r['model'] == 'human') == (r['condition'] == 'na')
        row = {'article_id': aid, 'reference_id': r['event_id'], 'source': r['source'], 'model': model,
               'condition': condition, 'topic_code': r['topic']}
        for c in score_cols:
            row[c] = number(r[c], f"{r['article_id']} {c}")
        distance.append(row)
    assert {r['article_id'] for r in distance} == all_ids and len(distance) == N_ART

    # emotion-dynamics track: one row per segment, consensus scores joined with the segment boundaries
    vad = {r['segment_uid']: r for r in read_csv(p('results', 'emotion_dynamics', 'llm_judge', 'consensus_vad_K8.csv'))}
    ekman = {r['segment_uid']: r for r in read_csv(p('results', 'emotion_dynamics', 'llm_judge', 'consensus_ekman7_K8.csv'))}
    bounds = read_csv(p('data', 'segments', 'segment_boundaries_K8.csv'))
    assert len(vad) == len(ekman) == len(bounds) == N_ART * K and set(vad) == set(ekman)
    emotion, checked = [], 0
    for b in bounds:
        uid = f"{b['article_uid']}__seg{b['segment_idx']}"
        v, e = vad[uid], ekman[uid]
        for key in ('article_uid', 'source', 'condition', 'segment_idx'):
            assert v[key] == e[key] == b[key], (uid, key)
        assert v['original_article_id'] == e['original_article_id'] == b['article_id'], uid
        human = b['source'] == 'human'
        assert b['article_uid'] in all_ids and human == (b['condition'] == ''), uid
        start, end = int(b['start_char']), int(b['end_char'])
        if not human:
            piece = text_of[b['article_uid']][start:end]
            assert hashlib.sha256(piece.encode('utf-8')).hexdigest() == b['segment_sha256'], uid
            checked += 1
        row = {'segment_id': uid, 'article_id': b['article_uid'], 'reference_id': b['article_id'],
               'source': 'human' if human else 'llm', 'model': None if human else b['source'],
               'condition': None if human else b['condition'], 'segment_idx': int(b['segment_idx']),
               'start_char': start, 'end_char': end, 'word_count': int(b['word_count']),
               'segment_sha256': b['segment_sha256']}
        for c in VAD:
            row[c] = number(v[c], f'{uid} {c}')
        for c in EKMAN:
            row[c] = number(e[c], f'{uid} {c}')
        emotion.append(row)
    assert {r['article_id'] for r in emotion} == all_ids and checked == N_GEN * K

    os.makedirs(args.out, exist_ok=True)
    tables = [('generated_articles', generated), ('reference_articles', references), ('extractions', extractions),
              ('distance_scores', distance), ('emotion_dynamics_scores', emotion)]
    for name, table in tables:
        path = os.path.join(args.out, name + '.jsonl')
        write_jsonl(path, table)
        data = open(path, 'rb').read()
        print(f'{name}.jsonl  {len(table)} rows  {len(data)} bytes  sha256 {hashlib.sha256(data).hexdigest()}')
    print(f'segment hashes of generated articles checked: {checked}')


if __name__ == '__main__':
    main()
