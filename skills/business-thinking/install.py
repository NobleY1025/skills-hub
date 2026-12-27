#!/usr/bin/env python3
"""Install this category using the shared work skills catalog."""
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here.parent))
    from install_work import main

    main(here.name)
