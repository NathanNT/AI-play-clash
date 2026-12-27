"""The hand of the attacker, late and a little clumsy: the same everywhere, or two scores do not compare.

    hand = Hand(attack)
    wait hand.late ticks before the first gesture
    x, y = hand.lands(x, y, allowed)        # for each placement, troop, hero or spell, in the order they are made

``allowed(x, y)`` tells whether a card may land there: inside the map, and not on a forbidden tile. When the tile it falls on is forbidden, the card lands
where it was aimed. The two numbers are drawn either way, so a refused tile does not move the rest.
"""

from random import Random


class Hand:
    def __init__(self, attack):
        self.late, self._draw = attack["hidden"]["late_ticks"], Random(attack["hidden"]["hand_seed"])

    def lands(self, x, y, allowed):
        there = x + self._draw.randint(-1, 1), y + self._draw.randint(-1, 1)
        return there if allowed(*there) else (x, y)
