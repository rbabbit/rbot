"""One visibility rule for the results feed and replay catalogue."""
import re

def listed(players, mask, result):
    if result != 'Finished' or mask not in (1, 2):
        return False
    if not isinstance(players, list) or len(players) != 2 or players[0] not in ('RBot', 'rbot 3'):
        return False
    name = players[1]
    return (isinstance(name, str) and bool(name.strip())
            and not re.fullmatch(r'(?:rbabbit|rbot)(?:_[0-9]+)?', name.strip().casefold()))
