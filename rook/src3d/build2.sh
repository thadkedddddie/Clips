e=$1; sed "s#./timing.json#./$e/timing.json#" eng.js > m_$e.js; cat common.js lib2.js $e.js overlay2.js >> m_$e.js
npx esbuild m_$e.js --bundle --format=iife --outfile=$e/b.js --log-level=error || exit 1
python3 - $e <<'P'
import base64,sys
f=base64.b64encode(open('f.woff2','rb').read()).decode()
open(sys.argv[1]+'/i.html','w').write('<meta charset=utf8><style>@font-face{font-family:Lilita;src:url(data:font/woff2;base64,'+f+')}body{margin:0}</style><body><script>document.fonts.load("80px Lilita").then(()=>{const s=document.createElement("script");s.src="b.js";document.body.append(s)})</script>')
P
