"""Count actions caused by hours of real people talking to someone else.

Usage: python false_actions.py tune|validation <pipeline>...

Every sentence is treated as one phrase caught by the microphone. Nobody says VOX, so
any result other than "ignore" is wrong. Nothing is carried out.
"""

import sys

from commands import PIPELINES
from common import RATE, RESULTS, load, rate_limit, write_csv
from wake import files

SETS = {
    'tune': {'fleurs_pt_br_dev': None, 'fleurs_en_us_dev': None},
    'validation': {
        'fleurs_pt_br_test': None,
        'fleurs_en_us_test': None,
        'mls_pt_test': 200,
        'ls_test': 400,
    },
}


def main(data: str, names: list[str]) -> None:
    for name in names:
        pipeline, rows, summary = PIPELINES[name](), [], []
        for folder, limit in SETS[data].items():
            count, answers, seconds = 0, 0, 0.0
            for path in files(folder, limit):
                samples = load(path)
                seconds += len(samples) / RATE
                intent, heard = pipeline(samples)
                action = str(intent.action)
                if action == 'ignore':
                    continue
                answers += 1
                count += action not in ('unknown', 'wake')
                rows.append(
                    {
                        'pipeline': name,
                        'source': folder,
                        'file': path.name,
                        'obtained': action,
                        'argument': intent.target,
                        'heard': heard,
                    }
                )
            hours = seconds / 3600
            summary.append(
                {
                    'pipeline': name,
                    'source': folder,
                    'hours': f'{hours:.2f}',
                    'actions': count,
                    'spoken_answers': answers,
                    'actions_per_hour_limit95': f'{rate_limit(count, hours):.2f}',
                }
            )
            print(summary[-1], flush=True)
        write_csv(RESULTS / 'false_actions' / f'{data}_{name}.csv', summary)
        if rows:
            write_csv(RESULTS / 'false_actions' / f'{data}_{name}_detail.csv', rows)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
