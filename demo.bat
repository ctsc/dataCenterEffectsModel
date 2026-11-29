@echo off
rem Launch NetLogo 7 with the Coweta data center SD model for the class demo.
rem NetLogo lives at C:\dev\nl704 (no spaces in path - required by the headless tooling).
start "" "C:\dev\nl704\NetLogo.exe" "%~dp0model\DataCenterSD.nlogox"
echo If the model did not open automatically: in NetLogo use File ^> Open and pick model\DataCenterSD.nlogox
echo Demo script: notes\demo_script.md - Config 1: press "Sail only", setup, go. Config 2: "+ Peach (all four)", cooling evap, drought on.
