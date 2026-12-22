# UltraCalc
### Modular calulator for desktops

### Architecture
+ The GUI creator is written in HTML
+ The extensions are parsed and the calculator backends and CLIs are C++

### Building A GUI extension 
1. Open uigen.html
2. Work on your GUI and export it as a .uce
3. Run the ultracalc cli and type ```uc ext install <gui.use>```

### Building
Just run make on the project and it'll compile into a ultracalc-cli file.