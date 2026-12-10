import sys
from airmouse.app import main
if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        from airmouse.selftest import run
        sys.exit(run(sys.argv[2]))
    main()
