# Start de site op http://localhost:8000 en ververst elk uur het wegwerk van NDW en het werk aan het spoor.
# Draaien: python3 start.py [poort]
import functools,http.server,os,sys,threading,time
import paginas,rss,spoorwerk,wegwerk
class Site(http.server.SimpleHTTPRequestHandler):
    def end_headers(s):s.send_header('Cache-Control','no-cache');super().end_headers()
    def log_message(s,*a):pass
def bijhouden():
    while True:
        try:oud=time.time()-os.path.getmtime(wegwerk.UIT)
        except OSError:oud=9e9
        if oud>3600:
            try:print('Spoorwerk ververst:',spoorwerk.ververs(stil=True),'meldingen',flush=True)
            except Exception as e:print('Spoorwerk ophalen is mislukt, het vorige bestand blijft staan:',e,flush=True)
            try:print('Wegwerk ververst:',wegwerk.ververs(stil=True),'meldingen',flush=True);paginas.maak(rss.maak(stil=True),stil=True)
            except Exception as e:print('Wegwerk ophalen is mislukt, ik probeer het over 10 minuten opnieuw:',e,flush=True)
        time.sleep(600)
if __name__=='__main__':
    poort=int(sys.argv[1]) if len(sys.argv)>1 else 8000
    threading.Thread(target=bijhouden,daemon=True).start()
    print(f'Open http://localhost:{poort}',flush=True)
    http.server.ThreadingHTTPServer(('',poort),functools.partial(Site,directory=os.path.join(wegwerk.HIER,'site'))).serve_forever()
