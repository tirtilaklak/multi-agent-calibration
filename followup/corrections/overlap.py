"""Exploratory exact text overlap check. Hashes and prompt text stay in memory."""
from io import BytesIO
from pathlib import Path
import sys, json, gzip
from hashlib import sha256
from urllib.request import urlopen
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rebuild import URL, SOURCE


def keys(data,expected):
    if sha256(data).hexdigest()!=expected:
        raise ValueError('unexpected archive')
    out=set()
    for b in gzip.GzipFile(fileobj=BytesIO(data)):
        prompt=' '.join(json.loads(b)['prompt'].casefold().split())
        out.add(sha256(prompt.encode()).digest())
    return out


if __name__=='__main__':
    if len(sys.argv)==3:
        bbh,mmlu=[Path(name).read_bytes()for name in sys.argv[1:]]
    elif len(sys.argv)==1:
        def download(url):
            with urlopen(url,timeout=90) as response:
                return response.read(33_554_432)
        bbh=download(URL)
        mmlu=download(URL.replace('debate_bbh','debate_mmlu_pro'))
    else:
        raise SystemExit('usage: python3 overlap.py [debate_bbh.jsonl.gz debate_mmlu_pro.jsonl.gz]')
    a=keys(bbh,SOURCE)
    b=keys(mmlu,'8e9f06aa729dc830983773e76f8a38260e9da474783878406b6b0f081e841093')
    print('Unique normalized prompts in BBH, MMLU-Pro, both:',len(a),len(b),len(a&b))
