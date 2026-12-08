"""Start the paperworld shell."""

from paperworld.config import config_dir
from paperworld.shell import Shell
from paperworld.store import Store


def main() -> None:
    """Open the global settings and run the shell."""
    store = Store(config_dir() / "settings.db")
    try:
        Shell(store).run()
    finally:
        store.close()


if __name__ == "__main__":
    main()
