# the whole swap: zsh v28/run.sh   (from the work folder; reads v28/before, writes the walker folder)
R="$1"
v/bin/python v28/swap.py v28/before "$R" || exit 1
v/bin/python v28/retuck_a.py && v/bin/python v28/retuck_b.py && v/bin/python v28/retuck_c.py && v/bin/python v28/retuck_d.py "$R"
v/bin/python v30/eofix.py "$R"
