"""Launch the desktop workbench or use the command-line interface."""
import sys

if __name__ == "__main__":
    if len(sys.argv) > 1:
        from interface.cli import run_cli
        run_cli()
    else:
        from interface.app import start_gui
        start_gui()
