"""Extract non-textual review indicators from the pinned SAUCE BBH ballots."""
import csv
import gzip
from hashlib import sha256
import io
import json
from math import isclose, isfinite
from pathlib import Path
import re
import string
import sys
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
URL = ("https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/resolve/9d071ea5a8a898892a74bc4656f21c42357c74ab/"
       "data/debate_bbh.jsonl.gz")
SOURCE = "f4447fafc97473bc5a371c6dc2333809ad3fbdb19e3943d0e01eab23c8a4f2dd"
TASKS = ['tracking_shuffled_objects_seven_objects', 'logical_deduction_seven_objects',
         'geometric_shapes', 'hyperbaton', 'salient_translation_error_detection']


def parse(v, letters, formatted):
    if formatted and v:
        m = re.fullmatch(r'\\text\{([A-Z])\}', v)
        if m:
            v = m[1]
    return v if v in letters else None


def extract(raw):
    if sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Source digest')
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator='\n')
    out.writerow('index task parser missing invalid votes d0 d1 h0 h1 h2'.split())
    seen = set()
    for i, line in enumerate(gzip.GzipFile(fileobj=io.BytesIO(raw))):
        r = json.loads(line)
        letters = re.findall(r'\(([A-Z])\)', r['prompt'])
        gold = r['answer'][1]
        if (r['source_index'] != i or r['question_uid'] in seen or
                (r['model'], r['protocol'], r['dataset']) != ('Qwen/Qwen3-4B','debate','bbh') or
                r['bbh_subset'] != TASKS[i//250] or r['answer'] != '(' + gold + ')' or
                letters != list(string.ascii_uppercase[:len(letters)]) or gold not in letters):
            raise ValueError(('source', i))
        seen.add(r['question_uid'])
        turns = r['round_outputs']
        scores = r['signals']['token_entropy']
        noise = r['observation_noise']['rounds']
        if not len(turns) == len(scores) == len(noise) == r['num_agents'] == r['num_rounds'] == 3:
            raise ValueError('history length')
        values = []
        for t, turn in enumerate(turns):
            h = noise[t]['token_entropy_t']
            if (turn['round_index'] != t or noise[t]['round_index'] != t or
                    [a['agent_index'] for a in turn['agents']] != [0,1,2] or
                    len(h) != 3 or not isfinite(scores[t]) or scores[t] < 0 or
                    not isclose(scores[t], sum(h)/3, rel_tol=0, abs_tol=1e-12)):
                raise ValueError(('round', i,t))
            values.append([a['parsed_answer'] for a in turn['agents']])
        missing = sum(not v for group in values for v in group)
        for parser in ('strict','formatted'):
            rounds = [[parse(v,letters,parser=='formatted') for v in vs] for vs in values]
            invalid = sum(not v for group in rounds for v in group) - missing
            votes = [vs[0] if len(set(vs))==1 else None for vs in rounds]
            grades = ''.join('-' if v is None else 'C' if v==gold else 'W' for v in votes)
            dissent = [sum(bool(v) and v != a for v in rounds[-1]) if a else -1 for a in votes[:2]]
            out.writerow((i,i//250,parser,missing,invalid,grades,*dissent,*scores))
    if len(seen) != 1250:
        raise ValueError('incomplete')
    return buf.getvalue().encode()


if __name__=='__main__':
    if len(sys.argv)==1:
        with urlopen(URL,timeout=60) as response:
            raw=response.read(5_000_000)
    elif len(sys.argv)==2:
        raw=Path(sys.argv[1]).read_bytes()
    else:
        raise SystemExit("usage: python3 rebuild.py [archive.gz]")
    if extract(raw)!=(HERE/'ballots.csv').read_bytes():
        raise ValueError('Rebuilt table differs')
    print('Rebuilt both parsers from 1,250 histories.')
