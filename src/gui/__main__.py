import sys

from src.gui.app import application, run


if __name__ == "__main__":
    if sys.argv[1:] in (["--check-install"], ["--check-server"]):
        from src.gui.self_check import check_install
        try:
            raise SystemExit(check_install(application(), with_server=sys.argv[1] == "--check-server"))
        except Exception:
            if sys.stderr is not None:
                import traceback
                traceback.print_exc()
            raise SystemExit(14)
    raise SystemExit(run())

