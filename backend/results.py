"""Permendagri 99/2018, lampiran A.2.b–c. Publication is a separate local decision."""
import hashlib
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

VERSION = 'Permendagri 99/2018 A.2.b-c v1'
LABELS = ('Sangat rendah', 'Rendah', 'Sedang', 'Tinggi', 'Sangat tinggi')
RULES = Path(__file__).with_name('rules.json')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


PARAMETERS = dict(thresholds=[19,28,37,46],labels=list(LABELS),stage="minimum",score="sum")


def individual(row, items, parameters=None):
    rules = parameters or PARAMETERS
    if row['status'] != 'Terverifikasi':
        return None
    try:
        answers = json.loads(row['answers'])
        if (not isinstance(answers, list) or len(answers) != 11 or len(items) != 11
                or any(len(v['levels']) != 5 for v in items)):
            return None
        levels = []
        for a, item in zip(answers, items):
            if (not isinstance(a, dict) or a.get('checked') != 'yes' or a.get('correction')
                    or str(a['level']) not in ('1', '2', '3', '4', '5')):
                return None
            n = int(a['level'])
            if item['levels'][n-1]['requires_link'] and not (a.get('link') or '').strip():
                return None
            levels.append(n)
    except (TypeError, ValueError, KeyError, AttributeError):
        return None
    score = sum(levels)
    band = 1 + sum(score > limit for limit in rules['thresholds'])
    stage = min(levels)
    return dict(org=row['org'], score=score, category=rules["labels"][band-1],
                stage=stage, level=rules["labels"][stage-1], limited=stage < band,
                lowest=[i for i, n in enumerate(levels, 1) if n == stage])


def calculation_reference(year, instrument_id, rule_version):
    try:
        policy=json.loads(RULES.read_text(encoding='utf-8-sig'))
    except (OSError,ValueError):
        return None
    if (isinstance(policy,dict) and policy.get('year')==year and policy.get('instrument')==instrument_id
            and policy.get('version')==VERSION and policy.get('rule_version')==rule_version
            and isinstance(policy.get('calculation_ref'),str)):
        return policy['calculation_ref'].strip() or None
    return None


def calculate(rows, year, items):
    progress = []
    scores = []
    for row in rows:
        result = row.get('saved_result') if 'saved_result' in row else individual(row, items)
        if result:
            scores.append(result)
        progress.append(dict(org=row['org'], status='Belum mengirim' if row['status']=='Draf'
                             else row['status'], result=result))
    report = dict(progress=progress, scores=[], signature=None, aggregate=None,
                  version=VERSION, reason='Verifikasi seluruh OPD belum selesai.')
    if not rows or len(scores) != len(rows):
        if any(p['status']=='Terverifikasi' and not p['result'] for p in progress):
            report['reason']='Periksa kembali kelengkapan bukti dan tingkat pada penilaian terverifikasi.'
        return report
    total = sum(s['score'] for s in scores)
    mean = (Decimal(total)/len(rows)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    report['aggregate'] = dict(total=total, count=len(rows), average=str(mean))
    report['reason']='Publikasi menunggu pengesahan aturan, daftar peserta dan ketentuan peringkat seri oleh Biro.'
    try:
        policy = json.loads(RULES.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return report
    if not (isinstance(policy, dict) and policy.get('version') == VERSION
            and policy.get('year') == year and isinstance(policy.get('approval'), str)
            and policy['approval'].strip() and policy.get('ties') in ('dense','competition')
            and policy.get('ranking') == 'score_desc'
            and policy.get('instrument') == digest(items)
            and policy.get('participants') == sorted(r['login'] for r in rows)):
        return report
    ranking = []
    for i, result in enumerate(sorted(scores, key=lambda x:-x['score'])):
        if i == 0 or result['score'] != ranking[-1]['score']:
            rank = len({x['score'] for x in ranking})+1 if policy['ties']=='dense' else i+1
        ranking.append({**{k:result[k] for k in ('org','score','category','stage','level')},'rank':rank})
    report.update(approval=policy, scores=ranking, reason=VERSION, signature=digest([policy, rows, ranking]))
    return report
