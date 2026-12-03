import sys
from ghostrig.cli import main

if __name__ == "__main__":
    main()
    if "--json" not in sys.argv:
        input("\nPremi INVIO per chiudere la finestra...")
