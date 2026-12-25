"""Classic Klondike Solitaire for the terminal (pure Python stdlib)."""

from __future__ import annotations

import copy
import random
from dataclasses import dataclass

from ..scores import record_best, should_colour

SUITS = ("S", "H", "D", "C")
SUIT_SYMBOLS = {"S": "♠", "H": "♥", "D": "♦", "C": "♣"}
RED_SUITS = {"H", "D"}
RANK_LABELS = {1: "A", 11: "J", 12: "Q", 13: "K"}

ANSI_RED = "\033[1;31m"
ANSI_WHITE = "\033[1;97m"
ANSI_DIM = "\033[2;90m"
ANSI_CYAN = "\033[1;36m"
ANSI_GREEN = "\033[1;32m"
ANSI_RESET = "\033[0m"


@dataclass
class Card:
    rank: int       # 1 (Ace) .. 13 (King)
    suit: str       # S, H, D, C
    face_up: bool = False

    @property
    def is_red(self) -> bool:
        return self.suit in RED_SUITS

    def label(self, colour: bool = False, unicode_suits: bool = True) -> str:
        if not self.face_up:
            text = "[##]"
            return f"{ANSI_DIM}{text}{ANSI_RESET}" if colour else text
        r = RANK_LABELS.get(self.rank, str(self.rank))
        s = SUIT_SYMBOLS[self.suit] if unicode_suits else self.suit
        raw = f"{r:>2}{s}"
        if not colour:
            return f"[{raw}]"
        c = ANSI_RED if self.is_red else ANSI_WHITE
        return f"{c}[{raw}]{ANSI_RESET}"


class KlondikeGame:
    """Pure, deterministic Klondike Solitaire engine with undo and hints."""

    def __init__(self, seed: int | None = None, draw_count: int = 1) -> None:
        self.seed = seed
        self.draw_count = 3 if draw_count == 3 else 1
        self.rng = random.Random(seed)
        self.stock: list[Card] = []
        self.waste: list[Card] = []
        self.foundations: dict[str, list[Card]] = {s: [] for s in SUITS}
        self.tableau: list[list[Card]] = [[] for _ in range(7)]
        self.score = 0
        self.moves = 0
        self._undo_stack: list[tuple] = []
        self.deal()

    def deal(self) -> None:
        deck = [Card(rank, suit, False) for suit in SUITS for rank in range(1, 14)]
        self.rng.shuffle(deck)
        self.foundations = {s: [] for s in SUITS}
        self.tableau = [[] for _ in range(7)]
        for col in range(7):
            for row in range(col + 1):
                card = deck.pop()
                card.face_up = (row == col)
                self.tableau[col].append(card)
        self.stock = deck
        self.waste = []
        self.score = 0
        self.moves = 0
        self._undo_stack.clear()

    def _snapshot(self) -> None:
        self._undo_stack.append(
            copy.deepcopy((self.stock, self.waste, self.foundations, self.tableau, self.score, self.moves))
        )
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)

    def undo(self) -> bool:
        if not self._undo_stack:
            return False
        (self.stock, self.waste, self.foundations, self.tableau, self.score, self.moves) = self._undo_stack.pop()
        return True

    @property
    def is_won(self) -> bool:
        return all(len(pile) == 13 for pile in self.foundations.values())

    def can_place_foundation(self, card: Card) -> bool:
        pile = self.foundations[card.suit]
        return card.rank == (len(pile) + 1)

    def can_place_tableau(self, card: Card, dest_col: int) -> bool:
        pile = self.tableau[dest_col]
        if not pile:
            return card.rank == 13
        top = pile[-1]
        return top.face_up and (top.is_red != card.is_red) and (card.rank == top.rank - 1)

    def draw(self) -> str:
        self._snapshot()
        if not self.stock:
            if not self.waste:
                self._undo_stack.pop()
                return "Stock and waste are both empty."
            self.stock = list(reversed(self.waste))
            for c in self.stock:
                c.face_up = False
            self.waste = []
            self.score = max(0, self.score - 20)
            self.moves += 1
            return "Recycled waste back into stock."
        drawn = []
        for _ in range(min(self.draw_count, len(self.stock))):
            card = self.stock.pop()
            card.face_up = True
            self.waste.append(card)
            drawn.append(card.label(colour=False))
        self.moves += 1
        return f"Drew {', '.join(drawn)}."

    def _flip_top(self, col: int) -> None:
        pile = self.tableau[col]
        if pile and not pile[-1].face_up:
            pile[-1].face_up = True
            self.score += 5

    def move_waste_to_foundation(self) -> tuple[bool, str]:
        if not self.waste:
            return False, "Waste pile is empty."
        card = self.waste[-1]
        if not self.can_place_foundation(card):
            return False, f"Cannot move {card.label(False)} to foundation."
        self._snapshot()
        self.waste.pop()
        self.foundations[card.suit].append(card)
        self.score += 10
        self.moves += 1
        return True, f"Moved {card.label(False)} to foundation."

    def move_waste_to_tableau(self, col: int) -> tuple[bool, str]:
        if not (0 <= col < 7):
            return False, "Column must be 1-7."
        if not self.waste:
            return False, "Waste pile is empty."
        card = self.waste[-1]
        if not self.can_place_tableau(card, col):
            return False, f"Cannot place {card.label(False)} on column {col + 1}."
        self._snapshot()
        self.waste.pop()
        self.tableau[col].append(card)
        self.score += 5
        self.moves += 1
        return True, f"Moved {card.label(False)} to column {col + 1}."

    def move_tableau_to_foundation(self, col: int) -> tuple[bool, str]:
        if not (0 <= col < 7) or not self.tableau[col]:
            return False, f"Column {col + 1} is empty."
        card = self.tableau[col][-1]
        if not self.can_place_foundation(card):
            return False, f"Cannot move {card.label(False)} to foundation."
        self._snapshot()
        self.tableau[col].pop()
        self.foundations[card.suit].append(card)
        self._flip_top(col)
        self.score += 10
        self.moves += 1
        return True, f"Moved {card.label(False)} to foundation."

    def move_tableau_to_tableau(self, src: int, dest: int, count: int | None = None) -> tuple[bool, str]:
        if not (0 <= src < 7 and 0 <= dest < 7) or src == dest:
            return False, "Choose two different columns 1-7."
        pile = self.tableau[src]
        if not pile:
            return False, f"Column {src + 1} is empty."
        face_up_indices = [i for i, c in enumerate(pile) if c.face_up]
        if not face_up_indices:
            return False, "No face-up cards to move."
        if count is not None:
            if count < 1 or count > len(face_up_indices):
                return False, f"Cannot move {count} card(s) from column {src + 1}."
            start_idx = len(pile) - count
            if not self.can_place_tableau(pile[start_idx], dest):
                return False, f"Cannot move {pile[start_idx].label(False)} to column {dest + 1}."
        else:
            # Automatically pick the deepest legal face-up stack that fits on dest.
            start_idx = None
            for idx in face_up_indices:
                if self.can_place_tableau(pile[idx], dest):
                    start_idx = idx
                    break
            if start_idx is None:
                return False, f"No legal move from column {src + 1} to column {dest + 1}."
        self._snapshot()
        moving = pile[start_idx:]
        del pile[start_idx:]
        self.tableau[dest].extend(moving)
        self._flip_top(src)
        self.moves += 1
        return True, f"Moved {len(moving)} card(s) from column {src + 1} to {dest + 1}."

    def auto_foundation(self) -> int:
        """Auto-move all immediately legal cards to foundations."""
        moved = 0
        while True:
            progress = False
            if self.waste and self.can_place_foundation(self.waste[-1]):
                ok, _ = self.move_waste_to_foundation()
                if ok:
                    moved += 1
                    progress = True
            for col in range(7):
                if self.tableau[col] and self.can_place_foundation(self.tableau[col][-1]):
                    ok, _ = self.move_tableau_to_foundation(col)
                    if ok:
                        moved += 1
                        progress = True
            if not progress:
                break
        return moved

    def hint(self) -> str:
        if self.waste and self.can_place_foundation(self.waste[-1]):
            return f"Hint: move waste {self.waste[-1].label(False)} to foundation ('w f')."
        for col in range(7):
            if self.tableau[col] and self.can_place_foundation(self.tableau[col][-1]):
                return f"Hint: move column {col + 1} {self.tableau[col][-1].label(False)} to foundation ('{col + 1} f')."
        for src in range(7):
            pile = self.tableau[src]
            for idx, card in enumerate(pile):
                if not card.face_up:
                    continue
                for dest in range(7):
                    if src == dest:
                        continue
                    if self.can_place_tableau(card, dest):
                        # Avoid suggesting pointless King shuffles between empty columns.
                        if card.rank == 13 and idx == 0 and not self.tableau[dest]:
                            continue
                        return f"Hint: move column {src + 1} -> column {dest + 1} ('{src + 1} {dest + 1}')."
        if self.waste:
            for dest in range(7):
                if self.can_place_tableau(self.waste[-1], dest):
                    return f"Hint: move waste {self.waste[-1].label(False)} -> column {dest + 1} ('w {dest + 1}')."
        if self.stock or self.waste:
            return "Hint: draw from the stock ('d')."
        return "No obvious moves left — try 'u' to undo or 'new' to redeal."

    def render(self, colour: bool = False) -> str:
        header = f"KLONDIKE SOLITAIRE (Draw-{self.draw_count})   Score: {self.score}   Moves: {self.moves}"
        if colour:
            header = f"{ANSI_CYAN}{header}{ANSI_RESET}"
        stock_str = f"[{len(self.stock):2d}]" if self.stock else "[  ]"
        waste_cards = " ".join(c.label(colour) for c in self.waste[-3:]) or "[   ]"
        founds = []
        for s in SUITS:
            pile = self.foundations[s]
            founds.append(pile[-1].label(colour) if pile else f"[ {SUIT_SYMBOLS[s]} ]")
        lines = [
            header,
            "-" * 58,
            f"Stock {stock_str}   Waste: {waste_cards}",
            f"Foundations:  {'  '.join(founds)}",
            "",
            "  " + "   ".join(f"  {i}  " for i in range(1, 8)),
        ]
        max_len = max((len(p) for p in self.tableau), default=0)
        for row in range(max(1, max_len)):
            cells = []
            for col in range(7):
                pile = self.tableau[col]
                if row < len(pile):
                    card = pile[row]
                    cells.append(card.label(colour) + " " * (6 - len(card.label())))
                else:
                    cells.append("      ")
            lines.append("  " + "  ".join(cells).rstrip())
        return "\n".join(lines)


SOLITAIRE_HELP = """Commands:
  d             Draw from stock (or recycle waste)
  w <1-7>       Move top waste card to tableau column 1-7
  w f           Move top waste card to foundation
  <1-7> <1-7>   Move face-up stack between columns (add count: e.g. '3 5 2')
  <1-7> f       Move top card of column to foundation
  a             Auto-move all ready cards to foundations
  u             Undo last move
  h             Suggest a move (hint)
  new           Deal a fresh game
  q             Return to suite menu"""


def play_solitaire(seed: int | None = None, draw_count: int = 1, no_colour: bool = False) -> int:
    colour = should_colour(no_colour=no_colour)
    game = KlondikeGame(seed=seed, draw_count=draw_count)
    msg = "Type 'd' to draw, 'w 3' or '2 5' to move, 'a' auto-foundation, 'h' hint, '?' help."
    while True:
        print("\n" + game.render(colour=colour))
        if msg:
            print(msg)
        if game.is_won:
            best = record_best("solitaire", game.score)
            print(f"\n*** YOU WON SOLITAIRE! Score: {game.score} (Best: {best}) in {game.moves} moves! ***")
            try:
                again = input("Play another deal? [Y/n] ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            if again in ("n", "no", "q", "quit"):
                return 0
            game = KlondikeGame(draw_count=draw_count)
            msg = "Fresh deal!"
            continue
        try:
            raw = input("\nsolitaire> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not raw:
            continue
        parts = raw.split()
        cmd = parts[0]
        if cmd in ("q", "quit", "exit"):
            return 0
        if cmd in ("?", "help"):
            msg = SOLITAIRE_HELP
        elif cmd in ("d", "draw"):
            msg = game.draw()
        elif cmd in ("a", "auto"):
            n = game.auto_foundation()
            msg = f"Auto-moved {n} card(s) to foundation." if n else "No cards ready for foundation."
        elif cmd in ("u", "undo"):
            msg = "Undid last move." if game.undo() else "Nothing to undo."
        elif cmd in ("h", "hint"):
            msg = game.hint()
        elif cmd == "new":
            game = KlondikeGame(draw_count=draw_count)
            msg = "Dealt a new game."
        elif cmd == "w" and len(parts) == 2:
            if parts[1] in ("f", "found", "foundation"):
                _, msg = game.move_waste_to_foundation()
            elif parts[1].isascii() and parts[1].isdigit():
                _, msg = game.move_waste_to_tableau(int(parts[1]) - 1)
            else:
                msg = "Use 'w <1-7>' or 'w f'."
        elif cmd.isascii() and cmd.isdigit() and len(parts) in (2, 3):
            src = int(cmd) - 1
            if parts[1] in ("f", "found", "foundation"):
                _, msg = game.move_tableau_to_foundation(src)
            elif parts[1].isascii() and parts[1].isdigit():
                dest = int(parts[1]) - 1
                if len(parts) == 3 and not (parts[2].isascii() and parts[2].isdigit()):
                    msg = "Count must be a number."
                else:
                    cnt = int(parts[2]) if len(parts) == 3 else None
                    _, msg = game.move_tableau_to_tableau(src, dest, cnt)
            else:
                msg = "Use '<src> <dest>' or '<src> f'."
        else:
            msg = "Unknown command. Type '?' for help."
