"""Distill the pinned public SAUCE file without copying questions or responses."""
import csv
import gzip
from hashlib import sha256
import io
import json
from math import isclose, isfinite
from pathlib import Path
from string import ascii_uppercase
import sys
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = ("https://huggingface.co/datasets/Tyrion279/SAUCE-Qwen3-4B-Rollouts/"
       "resolve/9d071ea5a8a898892a74bc4656f21c42357c74ab/data/debate_mmlu_pro.jsonl.gz")
SHA = "8e9f06aa729dc830983773e76f8a38260e9da474783878406b6b0f081e841093"


def outcome(votes, valid, gold):
    valid = set(valid)
    if len(votes) != 3 or gold not in valid:
        raise ValueError("bad ballot count or key")
    missing = sum(v in (None, "") for v in votes)
    invalid = sum(v not in (None, "") and v not in valid for v in votes)
    unanimous = not (missing or invalid) and len(set(votes)) == 1
    return ("C" if votes[0] == gold else "W") if unanimous else "-", missing, invalid


def extract(data):
    if sha256(data).hexdigest() != SHA:
        raise ValueError("source digest mismatch")
    dest = io.StringIO()
    writer = csv.writer(dest, lineterminator="\n")
    writer.writerow(("index", "stem", "fold", "n_options", "votes", "missing", "invalid", "h0", "h1", "h2"))
    seen, stems = set(), {}
    for i, line in enumerate(gzip.GzipFile(fileobj=io.BytesIO(data))):
        r = json.loads(line)
        if (r["source_index"] != i or r["model"] != "Qwen/Qwen3-4B" or
                r["protocol"] != "debate" or r["dataset"] != "mmlu_pro" or
                r["question_uid"] in seen or r["num_agents"] != 3 or
                r["num_rounds"] != 3 or not 2 <= len(r["options"]) <= 10):
            raise ValueError(f"unexpected record at index {i}")
        seen.add(r["question_uid"])
        stem = " ".join(r["prompt"].casefold().split())
        group = stems.setdefault(stem, i)
        fold = sha256(stem.encode()).digest()[0] // 64
        valid = ascii_uppercase[:len(r["options"])]
        scores = r["signals"]["token_entropy"]
        rounds = r["round_outputs"]
        noise = r["observation_noise"]["rounds"]
        if not len(rounds) == len(scores) == len(noise) == 3:
            raise ValueError("missing round")
        grades, missing, invalid = "", 0, 0
        for t, turn in enumerate(rounds):
            agents = turn["agents"]
            entropies = noise[t]["token_entropy_t"]
            if (turn["round_index"] != t or noise[t]["round_index"] != t or
                    [a["agent_index"] for a in agents] != [0, 1, 2] or
                    len(entropies) != 3 or not isfinite(scores[t]) or scores[t] < 0 or
                    not isclose(scores[t], sum(entropies)/3, rel_tol=0, abs_tol=1e-12)):
                raise ValueError(f"bad round at index {i}")
            grade, m, b = outcome([a["parsed_answer"] for a in agents], valid, r["answer"])
            grades += grade
            missing += m
            invalid += b
        writer.writerow((i, group, fold, len(valid), grades, missing, invalid, *scores))
    if len(seen) != 12032:
        raise ValueError("incomplete source")
    return dest.getvalue().encode()


if __name__ == "__main__":
    if len(sys.argv) == 2:
        source = Path(sys.argv[1]).read_bytes()
    elif len(sys.argv) == 1:
        with urlopen(URL, timeout=90) as response:
            source = response.read(33_554_432)
    else:
        raise SystemExit("usage: python3 extract.py [debate_mmlu_pro.jsonl.gz]")
    if extract(source) != (ROOT / "histories.csv").read_bytes():
        raise SystemExit("derived histories differ")
    print("Source digest, 12,032 histories and derived CSV match.")
