# UltraCalc
### Modular calculator for desktops

### Using it
Open `UltraCalc.exe` and type an equation, like `3(9 / 3) + 8`. It follows the order of operations and understands
`+ - * / %`, `^` for powers, and parentheses.

`ultracalc-cli.exe` does the same in a terminal. Type `help` to see the commands, or get a single answer with
`ultracalc-cli --calcapi add 3 4`.

Your history and extensions are saved in the `UltraCalc` folder in your home folder.

### Architecture
+ The GUI creator is written in HTML
+ The backend is written in Python

### Building a GUI extension
1. Open uigen.html
2. Work on your GUI and export it as a .uce
3. Install it from the Extension menu, or run `ultracalc-cli ext install <gui.uce>`
4. Start it from the Extension menu, or run `ultracalc-cli ext start <name>`

Only install extensions you trust, they can run any code on your computer.

### Running from source
```
python -m pip install -r requirements.txt
python guiqt.py          # the app
python cli.py            # the terminal version
python -m unittest       # the tests
```

### Building the exe files
```
python -m pip install -r requirements.txt pyinstaller
python build.py
```
They end up in the `dist` folder.
