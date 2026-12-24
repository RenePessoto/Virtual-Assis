from datetime import datetime

import pytest

from virtual_assis.core import replies


@pytest.mark.parametrize(
    ('hour', 'minute', 'portuguese', 'english'),
    [
        (0, 0, 'É meia-noite.', "It's 12:00 AM."),
        (1, 1, 'É uma hora e 1 minuto.', "It's 1:01 AM."),
        (2, 30, 'São duas horas e 30 minutos.', "It's 2:30 AM."),
        (12, 0, 'É meio-dia.', "It's 12:00 PM."),
        (12, 10, 'É meio-dia e 10 minutos.', "It's 12:10 PM."),
        (21, 0, 'São vinte e uma horas.', "It's 9:00 PM."),
    ],
)
def test_time_is_said_naturally(hour, minute, portuguese, english):
    moment = datetime(2026, 1, 1, hour, minute)

    assert replies.time('pt', moment) == portuguese
    assert replies.time('en', moment) == english


@pytest.mark.parametrize(
    ('hour', 'portuguese', 'english'),
    [
        (5, 'Bom dia!', 'Good morning!'),
        (11, 'Bom dia!', 'Good morning!'),
        (12, 'Boa tarde!', 'Good afternoon!'),
        (17, 'Boa tarde!', 'Good afternoon!'),
        (18, 'Boa noite!', 'Good evening!'),
        (3, 'Boa noite!', 'Good evening!'),
    ],
)
def test_greeting_follows_the_clock(hour, portuguese, english):
    moment = datetime(2026, 1, 1, hour)

    assert replies.greeting('pt', moment) == portuguese
    assert replies.greeting('en', moment) == english
