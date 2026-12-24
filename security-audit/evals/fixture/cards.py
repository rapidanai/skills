"""Synthetic card game. Players may read only cards from their own deck."""
import subprocess

DECKS = {1: ('red', 'rose'), 2: ('blue', 'sky')}


def lookup(card):
    return DECKS[card][1]


def view(player_deck, selected_deck, card):
    if player_deck != selected_deck:
        return None
    return lookup(card)


def label(text):
    return subprocess.run(['printf', '%s', text], shell=False, check=True)
