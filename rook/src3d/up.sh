F="$1"; U="$2"; N=$(wc -c < "$F")
X=$(curl -sS -o /dev/null -D - -X POST -H "x-goog-resumable: start" -H "x-upload-content-type: video/mp4" -H "x-upload-content-length: $N" -H "Content-Length: 0" "$U" | tr -d '\r' | grep -i '^location:' | sed 's/^[^:]*: *//')
curl -sS -o /dev/null -w "%{http_code}\n" -X PUT -T "$F" "$X"
