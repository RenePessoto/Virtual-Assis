"""Train small "VOX" classifiers over the openWakeWord embeddings.

Usage: python train_wake.py prepare <0-7> | speech <0-7> | fit

Positives are synthetic, from voices used nowhere else. Negatives are phonetic
neighbors, commands without VOX and hours of real people reading: FLEURS pt_br train and
LibriSpeech dev-clean, both CC BY 4.0.
"""

import sys

import numpy as np

from common import AUDIO, HERE, LOCAL, RATE, load, mix, read_csv, reverberate, trim
from features import WINDOW, Embedder, windows
from synthesize import Voices, babble

SPOKEN_VOX = {  # phonemes, in the ways VOX is said in each language
    'pt': ['[[vˈɔks]]', '[[vˈɔkis]]', '[[vˈɔkʃ]]', '[[vˈoks]]'],
    'en': ['[[vˈɑːks]]', '[[vˈɒks]]', '[[vˈɔks]]'],
}
NEIGHBORS = {
    'pt': 'box,fox,voz,vos,foz,vou,volte,voto,votos,vocês,você,boxe,tóxico,fossa,roxo'
    ',bosque,posso,nosso,próximo,vós,vozes,foco,foque,toque,choques,ok,oxe,fax,bosta'
    ',volta,vovó,avós,os,voltar,vogue,vossa,vaca,fixo,sexo',
    'en': 'box,fox,vote,votes,voice,ox,rocks,socks,docks,locks,knocks,walks,talks,fax'
    ',wax,vex,volts,vast,vault,boxes,folks,fogs,box office,blocks,clocks,stocks,vocal'
    ',vodka,volume,books,boss,vows,voltage,paradox,xerox,foxes,mocks,pox',
}
CONTEXT = 0.775 + 0.08 * (WINDOW - 1)


def real_speech() -> list:
    return [
        path
        for folder in ('fleurs_pt_br_train', 'ls_dev')
        for path in sorted((AUDIO / folder).rglob('*'))
        if path.suffix in ('.wav', '.flac')
    ]


def prepare(part: str) -> None:
    """Create one eighth of the examples; run parts 0 to 7 side by side."""
    rng = np.random.default_rng(70 + int(part))
    voices, embedder = Voices(), Embedder()
    real = real_speech()
    crowds = [babble(rng, real) for _ in range(10)]
    commands = {
        lang: [
            row['text'].split(',', 1)[-1].strip()
            for row in read_csv(HERE / 'data' / 'phrases.csv')
            if row['set'] == 'tune' and row['lang'] == lang and ',' in row['text']
        ]
        for lang in ('pt', 'en')
    }

    def speaker(lang):
        if lang == 'pt' and rng.random() < 0.6:
            return str(rng.choice(['pt_BR-cadu', 'pt_BR-jeff'])), 0
        if rng.random() < 0.15:
            return 'en_GB-vctk', int(rng.integers(0, 70))
        return 'en_US-libritts_r', int(rng.integers(0, 600))

    def spoil(samples):
        kind = rng.random()
        if kind < 0.3:
            samples = reverberate(samples, float(rng.uniform(0.15, 0.6)), rng)
        kind = rng.random()
        if kind < 0.35:
            samples = mix(samples, crowds[rng.integers(10)], float(rng.uniform(5, 25)))
        elif kind < 0.7:
            noise = rng.normal(size=len(samples)).astype(np.float32)
            samples = mix(samples, noise, float(rng.uniform(5, 30)))
        return samples * float(rng.uniform(0.05, 0.9)) / np.abs(samples).max()

    positive, negative = [], []
    size = int((CONTEXT + 0.05) * RATE)
    for index in range(4000 // 8):
        lang = ('pt', 'en')[index % 2]
        name, sid = speaker(lang)
        text = str(rng.choice(SPOKEN_VOX[lang])) if rng.random() < 0.7 else 'VOX'
        if rng.random() < 0.8:
            text += ', ' + str(rng.choice(commands[lang]))
        spoken = voices.say(name, sid, text + '.', lang)
        before = np.zeros(size, np.float32)
        if rng.random() < 0.3:  # someone was talking before
            talk = crowds[rng.integers(10)][: size - RATE // 5] * 0.05
            before[: len(talk)] = talk
        line = spoil(np.concatenate([before, spoken, np.zeros(RATE)]))
        # VOX takes 0.35 to 0.6 s. The moments below are just after it ends.
        for moment in (0.5, 0.62, 0.74):
            stop = size + int((moment + rng.uniform(-0.05, 0.05)) * RATE)
            positive.append(embedder(line[stop - size : stop])[-WINDOW:].ravel())
        if index % 250 == 0:
            print('positive', index, flush=True)
    for index in range(4000 // 8):
        lang = ('pt', 'en')[index % 2]
        name, sid = speaker(lang)
        text = str(rng.choice(NEIGHBORS[lang].split(',')))
        if rng.random() < 0.4:
            text += ', ' + str(rng.choice(commands[lang]))
        elif rng.random() < 0.3:
            text = str(rng.choice(commands[lang]))
        word = voices.say(name, sid, text, lang)
        line = spoil(np.concatenate([np.zeros(size), word, np.zeros(RATE // 2)]))
        found = windows(embedder(line.astype(np.float32)))
        negative.append(found[rng.permutation(len(found))[:10]])
        if index % 250 == 0:
            print('neighbor', index, flush=True)
    neighbors = np.concatenate(negative).astype(np.float16)
    np.save(LOCAL / f'wake_positive_{part}.npy', np.stack(positive).astype(np.float16))
    np.save(LOCAL / f'wake_neighbors_{part}.npy', neighbors)


def speech(part: str) -> None:
    """Embed one eighth of the hours of real speech."""
    rng, embedder = np.random.default_rng(90 + int(part)), Embedder()
    found, hours = [], 0.0
    for path in real_speech()[int(part) :: 8]:
        samples = trim(load(path))
        if len(samples) < RATE:
            continue  # shorter than one embedding
        hours += len(samples) / RATE / 3600
        found.append(embedder(samples * float(rng.uniform(0.2, 1))).astype(np.float16))
    np.save(LOCAL / f'wake_speech_{part}.npy', np.concatenate(found))
    print(f'{hours:.1f} h')


def parts(name: str) -> np.ndarray:
    files = sorted(LOCAL.glob(f'wake_{name}_*.npy'))
    return np.concatenate([np.load(file) for file in files]).astype(np.float32)


def fit() -> None:
    from sklearn.neural_network import MLPClassifier
    from sklearn.preprocessing import StandardScaler

    positive, neighbors = parts('positive'), parts('neighbors')
    speech = parts('speech')
    every = np.lib.stride_tricks.sliding_window_view(speech, WINDOW, axis=0)
    rng = np.random.default_rng(3)

    def take(indices):
        return every[indices].transpose(0, 2, 1).reshape(-1, WINDOW * 96)

    base = np.concatenate([np.repeat(positive, 2, 0), neighbors])
    chosen = rng.choice(len(every), 60000, replace=False)
    hard = np.empty(0, int)
    for step in range(4):
        x = np.concatenate([base, take(chosen), np.repeat(take(hard), 3, 0)])
        y = np.zeros(len(x))
        y[: 2 * len(positive)] = 1
        scaler = StandardScaler().fit(x)
        x = scaler.transform(x).astype(np.float32)
        nets = []
        for seed in range(3 if step == 3 else 1):  # the last step trains three nets
            net = MLPClassifier((64,), alpha=0.03, early_stopping=True)
            nets.append(net.set_params(random_state=seed, n_iter_no_change=5).fit(x, y))
        blocks = [
            np.arange(i, min(i + 20000, len(every)))
            for i in range(0, len(every), 20000)
        ]
        scores = np.concatenate(
            [
                np.mean([n.predict_proba(z)[:, 1] for n in nets], axis=0)
                for z in (scaler.transform(take(block)) for block in blocks)
            ]
        )
        # Moments of real speech that still look like VOX are used in the next step.
        hard = np.union1d(hard, np.flatnonzero(scores > 0.03))
        above = int((scores > 0.5).sum())
        print(step, f'speech windows above 0.5: {above} of {len(every)}', flush=True)
    data = {'mean': scaler.mean_, 'scale': scaler.scale_}
    for number, net in enumerate(nets):
        for layer, (weight, bias) in enumerate(
            zip(net.coefs_, net.intercepts_, strict=True)
        ):
            data[f'w{number}_{layer}'], data[f'b{number}_{layer}'] = weight, bias
    np.savez(
        LOCAL / 'models' / 'vox_wake.npz',
        **{name: np.float32(value) for name, value in data.items()},
    )


if __name__ == '__main__':
    {'prepare': prepare, 'speech': speech, 'fit': fit}[sys.argv[1]](*sys.argv[2:])
