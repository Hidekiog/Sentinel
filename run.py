import sys

from src.main import main

if __name__ == "__main__":
    if "--gui" in sys.argv:
        from src.gui import run as run_gui

        run_gui()
    else:
        main()