"""Punto de entrada: `python3 -m rootcause` y el comando rootcause-linux-inspector."""
import sys
from .cli import main

if __name__ == '__main__':
    sys.exit(main())
