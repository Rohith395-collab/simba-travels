# Simba Travels - Car & Bus Booking
# Run:  python app.py   Then open: http://127.0.0.1:8000
# Bookings page:        http://127.0.0.1:8000/store
# No pip install needed - only Python built-in libraries.

import json, os, random
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BOOKINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bookings.json")

VEHICLES = [
    {"id":1,"img":"🚐","tamil":"வேன்","name":"Van (21 Seater)","seats":21,"per_km":35,"base":499},
    {"id":2,"img":"🚙","tamil":"பெரிய கார்","name":"Car (7 Seater)","seats":7,"per_km":20,"base":149},
]

PLACES = ["Kalpaganur","Attur","Salem","Namakkal","Rasipuram","Chennai","Coimbatore","Erode","Trichy","Madurai"]

PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Simba Travels</title><link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#1a237e">
<style>
body{font-family:Arial,sans-serif;margin:0;background:#f6f6f6}
header{background:#1a237e;color:#fff;padding:16px;position:sticky;top:0}
h1{margin:0;font-size:24px}.sub{font-size:13px;opacity:.85}
main{max-width:900px;margin:auto;padding:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px}
.card{background:#fff;border-radius:12px;padding:12px;box-shadow:0 1px 4px #0001;text-align:center;cursor:pointer;border:3px solid transparent}
.card.sel{border-color:#1a237e}
.pic{font-size:64px;line-height:1.2;background:#e8eaf6;border-radius:10px;padding:10px 0;margin-bottom:8px}
.tamil{font-size:17px;font-weight:bold}
button{background:#1a237e;color:#fff;border:0;border-radius:8px;padding:12px 18px;font-size:16px;cursor:pointer;width:100%}
input,select{width:100%;padding:12px;margin:6px 0;border:1px solid #ccc;border-radius:8px;box-sizing:border-box;font-size:15px}
label{font-weight:bold;font-size:14px}.hide{display:none}
.fare{background:#e8f5e9;border-radius:10px;padding:12px;font-size:18px;font-weight:bold;text-align:center;margin:10px 0}
#splash{animation:splashbg 4s ease forwards}
@keyframes splashbg{from{background-size:100% auto;filter:brightness(.75)}to{background-size:135% auto;filter:brightness(1.25)}}
#splash .title{opacity:0;animation:fadein 1s ease 2.2s forwards}
@keyframes fadein{to{opacity:1}}
</style></head><body>
<div id="splash" onclick="enter()" style="position:fixed;inset:0;z-index:99;background:#000 url(https://www.google.com/logos/fnbx/animal_sounds/lion.png) center/contain no-repeat;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding-bottom:60px">
<div class="title" style="color:#fff;font-size:34px;font-weight:bold;text-shadow:2px 2px 8px #000">🦁 Simba Travels</div>
<div class="title" style="color:#ffd54f;font-size:18px;margin:10px">Welcome to Simba Travels</div>
</div>
<header><h1>🦁 Simba Travels</h1><div class="sub">Car &amp; Bus Booking • Kalpaganur, Attur, Salem</div></header>
<main>
<div id="book">
<h3>1. Vehicle select pannunga / வாகனம் தேர்வு செய்யவும்</h3>
<div class="grid" id="grid"></div>
<h3>2. Trip details</h3>
<label>From / எங்கிருந்து</label><select id="from"></select>
<label>To / எங்கே</label><select id="to"></select>
<label>Date / தேதி</label><input id="date" type="date">
<label>Time / நேரம்</label><input id="time" type="time">
<label>Passengers / பயணிகள்</label><input id="pax" type="number" value="1" min="1">
<label>Your name / உங்கள் பெயர்</label><input id="name" placeholder="Name">
<label>Mobile / மொபைல்</label><input id="mobile" placeholder="Mobile number">
<div class="fare" id="fare">Fare: -</div>
<label>Payment</label><select id="pay"><option>Cash</option><option>UPI (GPay / PhonePe)</option><option>Card</option></select>
<button onclick="bookNow()">Book Now / புக் செய்யவும்</button>
</div>
<div id="done" class="hide"><h2>✅ Booking confirmed!</h2><p id="info"></p>
<p>1. Booking Simba Travels-ku vandhuruchu<br>2. Driver call pannuvanga<br>3. Vehicle time-ku varum<br>4. Happy journey!</p>
<button onclick="location.reload()">New Booking</button></div>
</main>
<script>
const VEHICLES=__VEHICLES__,PLACES=__PLACES__;let sel=VEHICLES[0],booked=[];
const grid=document.getElementById('grid');
function draw(){const dt=document.getElementById('date').value;const avail=VEHICLES.filter(v=>!booked.some(b=>b.vehicle==v.name&&b.date==dt));if(avail.length&&!avail.includes(sel))sel=avail[0];grid.innerHTML=avail.length?'':'<p><b>Indha date-la rendu vandiyum already booked. Vera date choose pannunga.</b></p>';avail.forEach(v=>{grid.innerHTML+=`<div class="card ${v.id==sel.id?'sel':''}" onclick="pick(${v.id})"><div class="pic">${v.img}</div><div class="tamil">${v.tamil}</div><b>${v.name}</b><br>${v.seats} seats<br>₹${v.per_km}/km</div>`});fare()}
function pick(id){sel=VEHICLES.find(v=>v.id==id);draw()}
['from','to'].forEach(id=>{const s=document.getElementById(id);PLACES.forEach(p=>s.innerHTML+=`<option>${p}</option>`);s.onchange=fare});
document.getElementById('to').selectedIndex=2;
function km(){const a=PLACES.indexOf(document.getElementById('from').value),b=PLACES.indexOf(document.getElementById('to').value);return Math.max(10,Math.abs(a-b)*35)}
function fare(){document.getElementById('fare').textContent=`Fare: ₹${sel.base+km()*sel.per_km} (${km()} km approx)`}
async function bookNow(){
 const d={vehicle:sel.name,from:fromEl(),to:document.getElementById('to').value,date:document.getElementById('date').value,time:document.getElementById('time').value,pax:document.getElementById('pax').value,name:document.getElementById('name').value,mobile:document.getElementById('mobile').value,fare:sel.base+km()*sel.per_km,payment:document.getElementById('pay').value};
 if(!d.name||!d.mobile||!d.date){alert('Name, mobile, date podunga');return}
 const r=await fetch('/api/book',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
 const j=await r.json();if(!r.ok){alert(j.error||'Indha date already booked');return}
 document.getElementById('book').classList.add('hide');document.getElementById('done').classList.remove('hide');
 document.getElementById('info').textContent=`Booking ID: ${j.booking_id} • ${d.vehicle} • ${d.from} → ${d.to} • ₹${d.fare}`;
}
function fromEl(){return document.getElementById('from').value}
document.getElementById('date').onchange=draw;
fetch('/api/booked').then(r=>r.json()).then(j=>{booked=j;draw()}).catch(()=>draw());
function roar(){try{const a=new Audio('https://www.google.com/logos/fnbx/animal_sounds/lion.mp3');a.volume=1;a.play().catch(()=>{})}catch(e){}}
roar();document.addEventListener('touchstart',roar,{once:true});document.addEventListener('click',roar,{once:true});
setTimeout(()=>{document.getElementById('splash').style.display='none'},4500);
draw();
</script></body></html>"""

def load_bookings():
    if os.path.exists(BOOKINGS_FILE):
        try:
            with open(BOOKINGS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

class Handler(BaseHTTPRequestHandler):
    def send_body(self, body, ctype="text/html; charset=utf-8", code=200):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            page = PAGE.replace("__VEHICLES__", json.dumps(VEHICLES)).replace("__PLACES__", json.dumps(PLACES))
            self.send_body(page)
        elif path == "/api/booked":
            self.send_body(json.dumps([{"vehicle":b.get("vehicle"),"date":b.get("date")} for b in load_bookings()]), "application/json")
        elif path == "/manifest.json":
            self.send_body(json.dumps({"name":"Simba Travels","short_name":"Simba Travels","start_url":"/","display":"standalone","background_color":"#ffffff","theme_color":"#1a237e","icons":[{"src":"/icon.svg","sizes":"any","type":"image/svg+xml","purpose":"any"}]}), "application/manifest+json")
        elif path == "/icon.svg":
            self.send_body('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="90" fill="#1a237e"/><text x="256" y="340" font-size="300" text-anchor="middle">🦁</text></svg>', "image/svg+xml")
        elif path == "/privacy":
            self.send_body("<h1>Simba Travels - Privacy Policy</h1><p>Simba Travels collects your name, mobile number and trip details only to confirm and complete your car/bus booking. We do not sell your information. Booking details are shared only with the driver assigned to your trip. To delete your data, contact Simba Travels, Kalpaganur, Attur, Salem.</p>")
        elif path == "/store":
            rows = "".join(
                f"<tr><td>{b.get('id','')}</td><td>{b.get('name','')}</td><td>{b.get('mobile','')}</td>"
                f"<td>{b.get('vehicle','')}</td><td>{b.get('from','')} → {b.get('to','')}</td>"
                f"<td>{b.get('date','')} {b.get('time','')}</td><td>{b.get('pax','')}</td>"
                f"<td>₹{b.get('fare','')}</td><td>{b.get('payment','')}</td></tr>"
                for b in load_bookings())
            self.send_body(f"<h1>Simba Travels - Bookings</h1><table border=1 cellpadding=6>"
                           f"<tr><th>ID</th><th>Name</th><th>Mobile</th><th>Vehicle</th><th>Trip</th><th>When</th><th>Pax</th><th>Fare</th><th>Payment</th></tr>{rows}</table>"
                           f"<p>Total bookings: {len(load_bookings())}</p>")
        else:
            self.send_body("Not found", code=404)

    def do_POST(self):
        if urlparse(self.path).path == "/api/book":
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            bookings = load_bookings()
            if any(b.get("vehicle")==data.get("vehicle") and b.get("date")==data.get("date") for b in bookings):
                self.send_body(json.dumps({"error":"Indha vehicle indha date-la already booked"}), "application/json", 409); return
            data["id"] = "SIMBA" + str(random.randint(1000, 9999))
            bookings.append(data)
            with open(BOOKINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(bookings, f, ensure_ascii=False, indent=2)
            self.send_body(json.dumps({"booking_id": data["id"], "fare": data.get("fare")}), "application/json")
        else:
            self.send_body("Not found", code=404)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Simba Travels running at http://127.0.0.1:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
