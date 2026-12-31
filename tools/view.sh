cd $WORK/work; rm -f v9/cell_$2_*.png
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P c4.py -- "$PWD" "$@" </dev/null 2>&1 | grep -E "Error|line [0-9]"
../emg/px/venv/bin/python pj.py v9/$2.jpg v9/cell_$2_*.png
