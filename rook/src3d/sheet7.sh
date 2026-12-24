set -e
e=$1; shift; bash build7.sh $e; timeout 280 node r.mjs $e still $@
python3 - $e <<'P'
from PIL import Image;import glob,sys
e=sys.argv[1];f=sorted(glob.glob(e+'/s/*.jpg'))
s=Image.new('RGB',(8*248,441*(-(-len(f)//8))))
for i,x in enumerate(f): s.paste(Image.open(x).resize((248,441)),((i%8)*248,(i//8)*441))
s.save(e+'/sheet.jpg')
P
