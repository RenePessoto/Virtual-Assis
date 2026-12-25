"""Evaluate wake word detectors: activations, false activations and cost.

Usage: python wake.py tune
       python wake.py validation <detector>...

Tuning sweeps the settings; validation runs only the chosen ones. No sound is played,
no microphone is opened and no command is carried out.
"""

import sys

import numpy as np
import psutil
from common import (
    AUDIO,
    HERE,
    RATE,
    RESULTS,
    load,
    rate_limit,
    read_csv,
    wilson,
    write_csv,
)
from detectors import SherpaKws, TrainedVox

REAL = {  # hours of real people who never say VOX
    'tune': ('fleurs_pt_br_dev', 'fleurs_en_us_dev'),
    'validation': ('fleurs_pt_br_test', 'fleurs_en_us_test', 'mls_pt_test', 'ls_test'),
}
WORDS = ('mswc_pt_test', 'mswc_en_test')  # single words said by real people
# VOX starts at 0.5 s in every recording; later activations are not the wake word.
LATEST = 2.0

DETECTORS = {
    **{
        f'kws-{model}@{threshold}': lambda m=model, t=threshold: SherpaKws(m, t)
        for model in ('zh-en', 'gigaspeech')
        for threshold in (0.01, 0.03, 0.05, 0.1, 0.2, 0.35)
    },
    # The largest boost tried; more did not help.
    'kws-gigaspeech-boost6@0.02': lambda: SherpaKws('gigaspeech', 0.02, 6),
    **{
        f'trained@{threshold}': lambda t=threshold: TrainedVox(t)
        for threshold in (0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 0.98)
    },
}


def addressed(row: dict[str, str]) -> bool:
    return row['kind'] not in ('similar', 'other')


def files(folder: str, limit: int | None = None) -> list:
    found = sorted(
        p for p in (AUDIO / folder).rglob('*') if p.suffix in ('.wav', '.flac', '.opus')
    )
    if limit and len(found) > limit:
        found = [
            found[i]
            for i in np.random.default_rng(5).choice(len(found), limit, replace=False)
        ]
    return found


def evaluate(name: str, detector, data: str) -> tuple[list[dict], list[dict]]:
    process, detail, rows = (
        psutil.Process(),
        [],
        read_csv(HERE / 'data' / f'{data}.csv'),
    )
    for row in rows:
        moments = detector.detect(load(AUDIO / data / row['file']))
        ok = (
            any(0.5 <= m <= LATEST for m in moments)
            if addressed(row)
            else bool(moments)
        )
        detail.append(
            {
                'detector': name,
                'file': row['file'],
                'voice': row['voice'],
                'lang': row['lang'],
                'condition': row['condition'],
                'kind': row['kind'],
                'text': row['text'],
                'activated': int(ok),
                'moment': f'{moments[0]:.2f}' if moments else '',
            }
        )
    summary = []

    def add(group, part, hits, total, **more):
        low, high = wilson(hits, total)
        summary.append(
            {
                'detector': name,
                'set': data,
                'group': group,
                'part': part,
                'activated': hits,
                'total': total,
                'rate': f'{hits / max(total, 1):.4f}',
                'low95': f'{low:.4f}',
                'high95': f'{high:.4f}',
                'hours': '',
                'per_hour': '',
                'per_hour_limit95': '',
            }
            | more
        )

    said = [d for d in detail if addressed(d)]
    for part in ('all', 'pt', 'en'):
        some = [d for d in said if part in ('all', d['lang'])]
        add('vox', part, sum(d['activated'] for d in some), len(some))
    for condition in sorted({d['condition'] for d in said}):
        some = [d for d in said if d['condition'] == condition]
        add('vox', condition, sum(d['activated'] for d in some), len(some))
    for kind in ('similar', 'other'):
        some = [d for d in detail if d['kind'] == kind]
        add(kind, 'all', sum(d['activated'] for d in some), len(some))
    if data == 'validation':
        for folder in WORDS:
            chosen = files(folder, 3000)
            hits = [
                p.name.split('_common')[0]
                for p in chosen
                if detector.detect(np.pad(load(p), (RATE // 2, RATE // 2)))
            ]
            print('   words', folder, sorted(hits))
            add('real_words', folder, len(hits), len(chosen))
    total_events, total_hours, spent = 0, 0.0, 0.0
    for folder in REAL[data]:
        events, seconds, before = 0, 0.0, sum(process.cpu_times()[:2])
        for path in files(folder):
            samples = load(path)
            seconds += len(samples) / RATE
            events += len(detector.detect(samples))
        spent += sum(process.cpu_times()[:2]) - before
        hours = seconds / 3600
        total_events, total_hours = total_events + events, total_hours + hours
        add(
            'real_speech',
            folder,
            events,
            0,
            hours=f'{hours:.2f}',
            per_hour=f'{events / hours:.2f}',
            per_hour_limit95=f'{rate_limit(events, hours):.2f}',
        )
    add(
        'real_speech',
        'all',
        total_events,
        0,
        hours=f'{total_hours:.2f}',
        per_hour=f'{total_events / total_hours:.2f}',
        per_hour_limit95=f'{rate_limit(total_events, total_hours):.2f}',
    )
    print(
        f'{name:22} VOX {summary[0]["rate"]} pt {summary[1]["rate"]} en {summary[2]["rate"]}'
        f' similar {sum(d["activated"] for d in detail if d["kind"] == "similar")}'
        f' other {sum(d["activated"] for d in detail if d["kind"] == "other")}'
        f' false/h {total_events / total_hours:.2f} in {total_hours:.1f} h, CPU {spent / total_hours / 36:.2f}%',
        flush=True,
    )
    return detail, summary


def main(data: str, names: list[str]) -> None:
    for name in names or DETECTORS:
        detail, summary = evaluate(name, DETECTORS[name](), data)
        write_csv(RESULTS / 'wake' / f'{data}_{name}_detail.csv', detail)
        write_csv(RESULTS / 'wake' / f'{data}_{name}.csv', summary)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
