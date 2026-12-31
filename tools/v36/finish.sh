# skin on the solved surface, clothes lifted the same, packed for the test page. finish.sh <m|f> <move> <tag> <loop start> <loop length> <hands> [WK folder] ; hands = folder with b/hand_geo.npz and out/HA_hand*.npy
S=$WORK;T=$S/ppf/t;Y=$S/work/v/bin/python;export OMP_NUM_THREADS=4;sex=$1 mv=$2 tag=$3;export HP=$S/$6
if [ -n "$7" ];then export WK=$7 POSE=1;fi
if [ $sex = f ];then cd $S/work/F;P=../../ppfF;export FEM=1;else cd $S/work;P=../ppf;export HIS=1;fi
$Y $T/skin4.py $P $mv ${tag}_body.npy ${tag}_skin.npy 1 HA && $Y $T/lift.py $P $mv $tag ${tag}_skin.npy && $Y $T/webpack.py $P $mv $tag $4 $5 24 24 14000 $S/web/P/$sex/$mv && cp $S/web/P/$sex/$mv/* "$FLEXMIGO/research/test-bsquat/new${sex%m}/$mv/"
