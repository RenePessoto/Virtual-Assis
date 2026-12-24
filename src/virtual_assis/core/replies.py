"""What VOX says, in Portuguese and English."""

from datetime import datetime

from virtual_assis.core.intents import Language

AWAKE = {'pt': 'Sim?', 'en': 'Yes?'}
NOT_UNDERSTOOD = {
    'pt': 'Desculpe, não entendi o comando.',
    'en': "Sorry, I didn't understand the command.",
}
GOODBYE = {'pt': 'Até logo!', 'en': 'Goodbye!'}
OPENED = {'pt': 'Abri {}.', 'en': 'I opened {}.'}
SEARCHED = {'pt': 'Pesquisei por {}.', 'en': 'I searched for {}.'}
NOT_OPENED = {'pt': 'Não consegui abrir {}.', 'en': "I couldn't open {}."}
BROWSER = {'pt': 'o navegador', 'en': 'the browser'}

_WEEKDAYS = (
    'segunda-feira',
    'terça-feira',
    'quarta-feira',
    'quinta-feira',
    'sexta-feira',
    'sábado',
    'domingo',
)
_MONTHS = (
    'janeiro',
    'fevereiro',
    'março',
    'abril',
    'maio',
    'junho',
    'julho',
    'agosto',
    'setembro',
    'outubro',
    'novembro',
    'dezembro',
)
# Hours are feminine in Portuguese, but voices read the digits as masculine.
_FEMININE_HOURS = {1: 'uma', 2: 'duas', 21: 'vinte e uma', 22: 'vinte e duas'}


def greeting(language: Language, now: datetime) -> str:
    if 5 <= now.hour < 12:
        return {'pt': 'Bom dia!', 'en': 'Good morning!'}[language]
    if 12 <= now.hour < 18:
        return {'pt': 'Boa tarde!', 'en': 'Good afternoon!'}[language]
    return {'pt': 'Boa noite!', 'en': 'Good evening!'}[language]


def time(language: Language, now: datetime) -> str:
    if language == 'en':
        return f"It's {now.hour % 12 or 12}:{now:%M} {'AM' if now.hour < 12 else 'PM'}."
    if now.hour == 0:
        hours = 'É meia-noite'
    elif now.hour == 12:
        hours = 'É meio-dia'
    else:
        number = _FEMININE_HOURS.get(now.hour, now.hour)
        hours = f'É {number} hora' if now.hour == 1 else f'São {number} horas'
    if now.minute == 0:
        return f'{hours}.'
    return f'{hours} e {now.minute} minuto{"" if now.minute == 1 else "s"}.'


def date(language: Language, now: datetime) -> str:
    if language == 'en':
        return f'Today is {now:%A, %B} {now.day}, {now.year}.'
    weekday, month = _WEEKDAYS[now.weekday()], _MONTHS[now.month - 1]
    return f'Hoje é {weekday}, {now.day} de {month} de {now.year}.'
