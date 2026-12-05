import base64, json
h = open('index.html').read()
b64 = lambda f, mt: f'data:{mt};base64,' + base64.b64encode(open(f, 'rb').read()).decode()
emb = dict(data=json.load(open('data.json')), earth=b64('assets/earth-blue-marble.jpg', 'image/jpeg'),
           topo=b64('assets/earth-topology.png', 'image/png'), sky=b64('assets/night-sky.jpg', 'image/jpeg'),
           night=b64('assets/earth-night.jpg', 'image/jpeg'), water=b64('assets/earth-water.png', 'image/png'))
tag = '<script>window.EMBED=' + json.dumps(emb, separators=(',', ':')) + ';</script>\n'
h = h.replace('<script src="https://cdnjs', tag + '<script src="https://cdnjs', 1)
open('beyond_gravity_fairing_tracker_standalone.html', 'w').write(h)
print(round(len(h) / 1e6, 2), 'MB')
