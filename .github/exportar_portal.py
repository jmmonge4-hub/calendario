# Copia tus guardias, permisos y festivos de la planificación a planif.json,
# para que generar_ics.py genere calendario.ics con datos actuales.
# Desde el 20-11-2026 la planificación solo deja leer con sesión: se entra
# igual que en el portal, con tu código (PIN), que va en el secreto
# PORTAL_CODIGO de GitHub. Solo lee de Firestore; no escribe nada allí.
# Si no puede leer, sale con error: mejor una tarea en rojo que un
# calendario.ics viejo en silencio.
import hashlib, json, os, sys, unicodedata, urllib.error, urllib.parse, urllib.request

PROYECTO = "padel-gestor"
CLAVE = os.environ.get("FIREBASE_API_KEY", "")
CODIGO = os.environ.get("PORTAL_CODIGO", "")
MEDICO = "juan manuel"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROYECTO}/databases/(default)/documents"

if not CODIGO:
    sys.exit("Falta el secreto PORTAL_CODIGO (tu código del portal) en GitHub: "
             "Settings > Secrets and variables > Actions.")
if not CLAVE:
    sys.exit("Falta FIREBASE_API_KEY.")

def post(url, datos):
    req = urllib.request.Request(url, data=json.dumps(datos).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def get(url, token):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def valor(v):
    if "mapValue" in v: return {k: valor(x) for k, x in v["mapValue"].get("fields", {}).items()}
    if "arrayValue" in v: return [valor(x) for x in v["arrayValue"].get("values", [])]
    if "integerValue" in v: return int(v["integerValue"])
    for t in ("stringValue", "doubleValue", "booleanValue"):
        if t in v: return v[t]
    return None

def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn").lower()

# Misma cuenta de Firebase que calcula el portal a partir del código
# (cuentaDeCodigo en app.js / seguridad.js de centro-de-salud).
h = hashlib.sha256(("cs-villarramiel/acceso/v1/" + CODIGO.strip().lower()).encode()).hexdigest()
correo, clave = f"u{h[:32]}@portal-villarramiel.web.app", f"cs1-{h[32:]}"
try:
    sesion = post(f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={CLAVE}",
                  {"email": correo, "password": clave, "returnSecureToken": True})
    token = sesion["idToken"]
    doc = get(f"{BASE}/villarramiel/turnos_guardias?key={CLAVE}", token)
except urllib.error.HTTPError as e:
    sys.exit(f"No se pudo leer la planificación ({e.code}). "
             "Revisa que PORTAL_CODIGO sea tu código del portal.")
except (urllib.error.URLError, KeyError) as e:
    sys.exit(f"No se pudo leer la planificación: {e}")

planif = {k: valor(v) for k, v in doc["fields"].items()}
trabajadores = [w if isinstance(w, str) else (w or {}).get("nombre", "")
                for w in planif.get("trabajadores", [])]
yo = next((i for i, w in enumerate(trabajadores) if MEDICO in sin_tildes(str(w))), -1)
if yo < 0:
    sys.exit("No encuentro a Juan Manuel en la planificación.")

g, p, f = {}, {}, {}
for km, dias in (planif.get("asignaciones") or {}).items():
    ds = sorted(int(d) for d, w in (dias or {}).items() if int(w) == yo)
    if ds: g[km] = ds
for km, por_medico in (planif.get("permisos") or {}).items():
    ds = (por_medico or {}).get(str(yo)) or []
    if ds: p[km] = sorted(int(d) for d in ds)
for km, dias in (planif.get("festivos") or {}).items():
    if dias: f[km] = sorted(int(d) for d in dias)

with open("planif.json", "w", encoding="utf-8") as fh:
    json.dump({"g": g, "p": p, "f": f}, fh, ensure_ascii=False, separators=(",", ":"))
print(f"planif.json: {sum(len(v) for v in g.values())} guardias, "
      f"{sum(len(v) for v in p.values())} permisos, "
      f"{sum(len(v) for v in f.values())} festivos")
