"""What every tool that handles all the race forms shares: the sculptures of each race, its later forms and where loose pieces hang."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'drac3d'), str(HERE)]
import voxlib  # noqa: E402,F401
import drac_preview  # noqa: E402
import look  # noqa: E402
import ent  # noqa: E402,F401
import fiend  # noqa: E402,F401
import elf  # noqa: E402,F401
import fallen  # noqa: E402,F401
import fallen_beyond  # noqa: E402
import drac_beyond  # noqa: E402
import drac_wings  # noqa: E402,F401
import fiend_beyond  # noqa: E402
import ent_beyond  # noqa: E402
import elf_beyond  # noqa: E402
import beyond  # noqa: E402,F401
import fire  # noqa: E402,F401
import rig  # noqa: E402
import anims  # noqa: E402,F401

KEYS = ("draconico", "demon", "ent", "elfo", "fallen")
BASE = (0, 1, 2, 3)                                                      # what the game has today
PAST = {"draconico": drac_beyond, "demon": fiend_beyond, "ent": ent_beyond, "elfo": elf_beyond, "fallen": fallen_beyond}

# The wearer is not part of the shapes; ears and horns read the same texel of the skin as in game.
drac_preview.mannequin = lambda bone, half: []
look.skin_colour = lambda i, corners, shade: ((2 if sum(c[0] for c in corners) > 0 else 18) + i % 3, 12 + i // 3 % 2, round(255 * shade), "skin")


def hangs(name, whole):
    """The bone a loose piece hangs from."""
    if whole:
        return rig.FREE.get(name, "raiz")
    return name if name in ("adaga", "casaco_d", "casaco_e") else "head" if name in ("fases", "eclipse", "crescente") else "body" if name in ("manto", "cipo") else "raiz"
