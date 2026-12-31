cd $WORK/work
/Applications/Blender.app/Contents/MacOS/Blender -b -t ${TH:-3} --factory-startup --python-exit-code 1 -P c3.py -- "$PWD" "$@" > v9/$3.log 2>&1 </dev/null; echo "exit $?" >> v9/$3.log
