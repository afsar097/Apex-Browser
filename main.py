# ═══════════════════════════════════════════════════════════════════════
# APEX BROWSER v1.0 — Final Verified Build
# Auto Gmail Creator + Rotating Residential Proxy + Purple UI
# Phone is NEVER submitted. Skip-only. Rotate + retry.
# ═══════════════════════════════════════════════════════════════════════

import os
import json
import time
import math
import socket
import socketserver
import threading
import select
import random
import string
import secrets
import struct
import base64
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime
from collections import deque

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse
from kivy.graphics.texture import Texture
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen, NoTransition
from kivy.uix.modalview import ModalView
from kivy.uix.image import Image
from kivy.metrics import dp, sp
from kivy.animation import Animation

try:
    from jnius import PythonJavaClass, java_method, autoclass
    ANDROID = True
except Exception:
    ANDROID = False

# ═══════════════════════════════════════════════════════════════════════
# THEME
# ═══════════════════════════════════════════════════════════════════════

BG = (0.022, 0.018, 0.040, 1)
PANEL = (0.045, 0.038, 0.075, 0.96)
PANEL2 = (0.060, 0.050, 0.100, 0.96)
PURPLE = (0.60, 0.33, 0.98, 1)
PURPLE2 = (0.80, 0.58, 1.0, 1)
VIOLET_LINE = (0.46, 0.28, 0.82, 0.55)
CYAN = (0.25, 0.85, 1.0, 1)
GREEN = (0.22, 0.95, 0.68, 1)
DANGER = (0.95, 0.25, 0.32, 1)
WHITE = (0.97, 0.96, 1.0, 1)
MUTED = (0.64, 0.60, 0.78, 1)

SIGNUP_URL = ("https://accounts.google.com/signup/v2/createaccount"
              "?flowName=GlifWebSignupFlow&flowEntry=SignUp")
APP_NAME = "Apex Browser"
APP_VERSION = "1.0.0"

FIRST_NAMES = ["James","John","Robert","Michael","William","David","Richard","Joseph","Thomas","Charles","Daniel","Matthew","Anthony","Mark","Donald","Steven","Paul","Andrew","Joshua","Kenneth","Mary","Patricia","Jennifer","Linda","Elizabeth","Barbara","Susan","Jessica","Sarah","Karen","Nancy","Lisa","Betty","Margaret","Sandra","Ashley","Dorothy","Kimberly","Emily","Donna"]
LAST_NAMES = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson","White","Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker","Young","Allen","King"]
GENDERS = ["female", "male"]

DATA_LOCK = threading.Lock()
_PROXY_RUNNABLE = None
_CLEAR_RUNNABLE = None

# ═══════════════════════════════════════════════════════════════════════
# UTILS / STORAGE
# ═══════════════════════════════════════════════════════════════════════

def gen_password(n=14):
    chars = string.ascii_letters + string.digits + "!@#$%&*"
    return "".join(secrets.choice(chars) for _ in range(n))

def gen_account(recovery_email=""):
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    base = f"{first.lower()}.{last.lower()}"
    username = f"{base}{random.randint(1000, 9999)}"
    return {
        "firstName": first, "lastName": last,
        "baseUsername": base, "username": username,
        "email": f"{username}@gmail.com",
        "password": gen_password(),
        "birthDay": random.randint(1, 27),
        "birthMonth": random.randint(1, 12),
        "birthYear": random.randint(1985, 2001),
        "gender": random.choice(GENDERS),
        "recoveryEmail": recovery_email or "",
    }

def read_json(path, default):
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception:
        return default

def write_json_atomic(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)

def find_free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p

def parse_proxy_line(line):
    s = (line or "").strip()
    if not s:
        return None
    scheme = "http"
    if "://" in s:
        scheme, s = s.split("://", 1)
        scheme = scheme.lower()
    if scheme in ("socks5h", "socks"):
        scheme = "socks5"
    if scheme == "https":
        scheme = "http"
    if scheme not in ("http", "socks5"):
        scheme = "http"
    user = password = ""
    if "@" in s:
        auth, hostport = s.rsplit("@", 1)
        if ":" in auth:
            user, password = auth.split(":", 1)
        else:
            user = auth
    else:
        hostport = s
    if ":" not in hostport:
        return None
    host, port = hostport.rsplit(":", 1)
    try:
        port = int(port)
    except Exception:
        return None
    if not host or port <= 0:
        return None
    return {
        "scheme": scheme, "host": host.strip(), "port": port,
        "user": urllib.parse.unquote(user),
        "pass": urllib.parse.unquote(password),
    }

# ═══════════════════════════════════════════════════════════════════════
# LOCAL FORWARDER (HTTP + SOCKS5 upstream, hot-swappable)
# ═══════════════════════════════════════════════════════════════════════

UPSTREAM = {"scheme": "http", "host": "", "port": 0, "user": "", "pass": ""}
UPSTREAM_LOCK = threading.Lock()

def set_upstream(entry):
    with UPSTREAM_LOCK:
        if not entry:
            UPSTREAM.update({"scheme": "http", "host": "", "port": 0, "user": "", "pass": ""})
        else:
            UPSTREAM.update({
                "scheme": entry.get("scheme", "http"),
                "host": entry.get("host", ""),
                "port": int(entry.get("port", 0)),
                "user": entry.get("user", ""),
                "pass": entry.get("pass", ""),
            })

def snapshot_upstream():
    with UPSTREAM_LOCK:
        return dict(UPSTREAM)

def _recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise OSError("closed")
        buf += chunk
    return buf

def _socks5_connect(sock, user, pw, dhost, dport):
    if user:
        sock.sendall(b"\x05\x02\x00\x02")
    else:
        sock.sendall(b"\x05\x01\x00")
    resp = _recv_exact(sock, 2)
    if resp[1] == 0x02:
        u = user.encode()
        p = pw.encode()
        if len(u) > 255 or len(p) > 255:
            raise OSError("socks auth too long")
        sock.sendall(b"\x01" + bytes([len(u)]) + u + bytes([len(p)]) + p)
        r = _recv_exact(sock, 2)
        if r[1] != 0:
            raise OSError("socks auth failed")
    elif resp[1] != 0x00:
        raise OSError("socks method failed")
    hb = dhost.encode()
    if len(hb) > 255:
        raise OSError("host too long")
    req = b"\x05\x01\x00\x03" + bytes([len(hb)]) + hb + struct.pack("!H", dport)
    sock.sendall(req)
    head = _recv_exact(sock, 4)
    if head[1] != 0:
        raise OSError("socks connect failed")
    atyp = head[3]
    if atyp == 1:
        _recv_exact(sock, 4)
    elif atyp == 3:
        ln = _recv_exact(sock, 1)[0]
        _recv_exact(sock, ln)
    elif atyp == 4:
        _recv_exact(sock, 16)
    else:
        raise OSError("socks bad atyp")
    _recv_exact(sock, 2)

def open_upstream_tunnel(target_host, target_port, timeout=35):
    up = snapshot_upstream()
    if not up.get("host"):
        return socket.create_connection((target_host, target_port), timeout=timeout)
    sock = socket.create_connection((up["host"], up["port"]), timeout=timeout)
    sock.settimeout(timeout)
    if up["scheme"] == "socks5":
        _socks5_connect(sock, up["user"], up["pass"], target_host, target_port)
        return sock
    req = f"CONNECT {target_host}:{target_port} HTTP/1.1\r\nHost: {target_host}:{target_port}\r\n"
    if up["user"]:
        auth = base64.b64encode(f"{up['user']}:{up['pass']}".encode()).decode()
        req += f"Proxy-Authorization: Basic {auth}\r\n"
    req += "Proxy-Connection: keep-alive\r\n\r\n"
    sock.sendall(req.encode())
    resp = b""
    while b"\r\n\r\n" not in resp:
        chunk = sock.recv(4096)
        if not chunk:
            break
        resp += chunk
        if len(resp) > 65536:
            break
    first = resp.split(b"\r\n", 1)[0].decode("utf-8", "ignore")
    if " 200" not in first and " 201" not in first:
        sock.close()
        raise OSError("upstream refused: " + first)
    return sock

class _ProxyHandler(socketserver.StreamRequestHandler):
    timeout = 35

    def handle(self):
        try:
            self.connection.settimeout(self.timeout)
            line = self.rfile.readline(65536)
            if not line:
                return
            request_line = line.decode("utf-8", "ignore").strip()
            if not request_line:
                return
            headers = {}
            for _ in range(120):
                hl = self.rfile.readline(65536)
                if not hl:
                    break
                s = hl.decode("utf-8", "ignore")
                if s in ("\r\n", "\n"):
                    break
                if ":" in s:
                    k, v = s.split(":", 1)
                    headers[k.strip().lower()] = v.strip()
            parts = request_line.split()
            if len(parts) < 2:
                return
            method = parts[0].upper()
            target = parts[1]
            if method == "CONNECT":
                self._do_connect(target)
            else:
                self._do_http(method, target, headers)
        except Exception:
            pass

    def _do_connect(self, target):
        if ":" not in target:
            return
        th, tp = target.rsplit(":", 1)
        try:
            tp = int(tp)
        except Exception:
            return
        try:
            up = open_upstream_tunnel(th, tp, self.timeout)
        except Exception:
            self._send(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            return
        try:
            self._send(b"HTTP/1.1 200 Connection Established\r\n\r\n")
            self._relay(up)
        finally:
            try:
                up.close()
            except Exception:
                pass

    def _do_http(self, method, target, headers):
        up = snapshot_upstream()
        if target.startswith("http://") or target.startswith("https://"):
            p = urllib.parse.urlparse(target)
            host = p.hostname
            port = p.port or (443 if p.scheme == "https" else 80)
            path = p.path or "/"
            if p.query:
                path += "?" + p.query
        else:
            host = headers.get("host", "").split(":")[0]
            port = 80
            path = target
        if not host:
            return
        try:
            if not up.get("host"):
                sock = socket.create_connection((host, port), timeout=self.timeout)
                origin_form = True
            elif up["scheme"] == "socks5":
                sock = socket.create_connection((up["host"], up["port"]), timeout=self.timeout)
                _socks5_connect(sock, up["user"], up["pass"], host, port)
                origin_form = True
            else:
                sock = socket.create_connection((up["host"], up["port"]), timeout=self.timeout)
                origin_form = False
            sock.settimeout(self.timeout)
        except Exception:
            return
        try:
            if origin_form:
                req = f"{method} {path} HTTP/1.1\r\n"
            else:
                req = f"{method} http://{host}:{port}{path} HTTP/1.1\r\n"
            for k, v in headers.items():
                if k in ("proxy-authorization", "proxy-connection", "connection"):
                    continue
                req += f"{k}: {v}\r\n"
            if not origin_form and up["user"]:
                auth = base64.b64encode(f"{up['user']}:{up['pass']}".encode()).decode()
                req += f"Proxy-Authorization: Basic {auth}\r\n"
            req += "Connection: close\r\n\r\n"
            sock.sendall(req.encode())
            while True:
                data = sock.recv(16384)
                if not data:
                    break
                self.wfile.write(data)
                self.wfile.flush()
        except Exception:
            pass
        finally:
            try:
                sock.close()
            except Exception:
                pass

    def _send(self, data):
        try:
            self.wfile.write(data)
            self.wfile.flush()
        except Exception:
            pass

    def _relay(self, up):
        client = self.connection
        socks = [client, up]
        while True:
            try:
                r, _, _ = select.select(socks, [], [], 300)
                if not r:
                    return
                for s in r:
                    data = s.recv(16384)
                    if not data:
                        return
                    other = up if s is client else client
                    other.sendall(data)
            except Exception:
                return

class _ThreadedProxyServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

class Forwarder:
    def __init__(self):
        self.port = None
        self.server = None

    def start(self):
        self.port = find_free_port()
        self.server = _ThreadedProxyServer(("127.0.0.1", self.port), _ProxyHandler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self.port

    def stop(self):
        if self.server:
            try:
                self.server.shutdown()
                self.server.server_close()
            except Exception:
                pass
            self.server = None

def fetch_telemetry(port, timeout=20):
    t0 = time.time()
    proxy_url = f"http://127.0.0.1:{port}"
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": proxy_url, "https": proxy_url})
    )
    req = urllib.request.Request("https://ipwho.is/", headers={"User-Agent": "Mozilla/5.0"})
    with opener.open(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8", "ignore"))
    latency = int((time.time() - t0) * 1000)
    if data.get("success") is False:
        raise OSError(data.get("message", "telemetry failed"))
    conn = data.get("connection") or {}
    tz = data.get("timezone") or {}
    return {
        "ip": data.get("ip", "0.0.0.0"),
        "country": data.get("country", "Unknown"),
        "country_code": data.get("country_code", ""),
        "city": data.get("city", ""),
        "region": data.get("region", ""),
        "isp": conn.get("isp") or conn.get("org") or "Unknown",
        "asn": str(conn.get("asn", "")) or "Unknown",
        "timezone": tz.get("id", "UTC"),
        "lat": float(data.get("latitude", 0.0) or 0.0),
        "lng": float(data.get("longitude", 0.0) or 0.0),
        "latency": latency,
    }

# ═══════════════════════════════════════════════════════════════════════
# STEALTH JS
# ═══════════════════════════════════════════════════════════════════════

STEALTH_JS = r"""
(function(){
  try {
    if (window.__apex_stealth_applied) return;
    window.__apex_stealth_applied = true;
    var noise = (function(){
      var seed = (Date.now() ^ 0x1337 ^ (Math.random()*1000)) >>> 0;
      return function(){ seed = (seed*9301 + 49297) % 233280; return seed/233280.0; };
    })();
    var randInt = function(a,b){ return Math.floor(Math.random()*(b-a+1))+a; };
    var P = (typeof __ACTIVE_PROFILE__ !== "undefined") ? __ACTIVE_PROFILE__ : {};
    var PROFILE = Object.assign({
      ua: "Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
      platform: "Linux armv8l", vendor: "Google Inc.",
      renderer: "Adreno (TM) 740",
      width: 412, height: 892, dpr: 3.5,
      cores: 8, memory: 8, maxTouchPoints: 5,
      languages: ["en-US","en"],
      lat: 0.0, lng: 0.0, tz: "UTC"
    }, P);
    var mask = function(obj, props){
      if (!obj) return;
      for (var k in props){
        try {
          Object.defineProperty(obj, k, {
            get: (function(v){ return function(){ return v; }; })(props[k]),
            set: function(){}, configurable: true, enumerable: true
          });
        } catch(e){}
      }
    };
    try {
      if (window.android && window.android.os && window.android.os.Build){
        var B = window.android.os.Build;
        var build = { BRAND:"google", MODEL:"Pixel 7 Pro", DEVICE:"cheetah", MANUFACTURER:"Google", HARDWARE:"cheetah", FINGERPRINT:"google/cheetah/cheetah:13/TQ3A.230901.001/"+randInt(1000000,9999999)+":user/release-keys", ID:"TQ3A.220804.001", BOARD:"cheetah", TAGS:"release-keys", TIME:1694200000000, TYPE:"user", USER:"android-build", SERIAL:"R32C"+randInt(100000,999999) };
        var desc = {};
        for (var k in build) desc[k] = { get: (function(v){ return function(){ return v; }; })(build[k]), configurable: true, enumerable: true };
        Object.defineProperties(B, desc);
      }
    } catch(e){}
    try {
      mask(window, { devicePixelRatio: PROFILE.dpr });
      mask(window.screen, { width: PROFILE.width, height: PROFILE.height, availWidth: PROFILE.width, availHeight: PROFILE.height - 48 });
      mask(window, { innerWidth: PROFILE.width, innerHeight: PROFILE.height, outerWidth: PROFILE.width, outerHeight: PROFILE.height + 48, screenX:0, screenY:0, screenLeft:0, screenTop:0 });
    } catch(e){}
    try {
      mask(navigator, { userAgent: PROFILE.ua, platform: PROFILE.platform, vendor: PROFILE.vendor, hardwareConcurrency: PROFILE.cores, deviceMemory: PROFILE.memory, maxTouchPoints: PROFILE.maxTouchPoints, language: PROFILE.languages[0], languages: PROFILE.languages, webdriver: false, onLine: true });
    } catch(e){}
    try {
      var uad = { brands: [{brand:"Not_A Brand",version:"8"},{brand:"Chromium",version:"120"},{brand:"Google Chrome",version:"120"}], mobile: true, platform: "Android", getHighEntropyValues: function(){ return Promise.resolve({ model:"Pixel 7 Pro", platform:"Android", platformVersion:"13.0.0", architecture:"arm64", bitness:"64", fullVersion:"120.0.0.0", mobile:true }); } };
      Object.defineProperty(navigator, "userAgentData", { get: function(){ return uad; }, configurable: true, enumerable: true });
    } catch(e){}
    try {
      var proto = Object.getPrototypeOf(navigator);
      var arr = new Proxy([], { get: function(t,k){ if(k==="item") return function(i){return t[i];}; if(k==="refresh") return function(){}; return t[k]; } });
      Object.defineProperty(proto, "plugins", { get: function(){ return arr; }, configurable: true });
      Object.defineProperty(proto, "mimeTypes", { get: function(){ return arr; }, configurable: true });
    } catch(e){}
    try {
      Date.prototype.getTimezoneOffset = function(){ return Math.round(PROFILE.lng / 15) * -60; };
      var origRes = Intl.DateTimeFormat.prototype.resolvedOptions;
      if (origRes && !origRes.__apex){
        Intl.DateTimeFormat.prototype.resolvedOptions = function(){
          var o = origRes.call(this); o.timeZone = PROFILE.tz || "UTC"; return o;
        };
        Intl.DateTimeFormat.prototype.resolvedOptions.__apex = true;
      }
    } catch(e){}
    try {
      if (navigator.geolocation && !navigator.geolocation.__apex){
        navigator.geolocation.getCurrentPosition = function(ok){
          if (typeof ok === "function"){
            setTimeout(function(){ ok({ coords:{ accuracy: 80 + noise()*20, latitude: PROFILE.lat, longitude: PROFILE.lng }, timestamp: Date.now() }); }, 120 + Math.random()*120);
          }
        };
        navigator.geolocation.watchPosition = function(ok){
          if (typeof ok === "function"){
            setTimeout(function(){ ok({ coords:{ accuracy: 80 + noise()*20, latitude: PROFILE.lat, longitude: PROFILE.lng }, timestamp: Date.now() }); }, 100);
          }
          return 1;
        };
        navigator.geolocation.__apex = true;
      }
    } catch(e){}
    try {
      var patchGL = function(Proto){
        if (!Proto || !Proto.prototype || Proto.prototype.getParameter.__apex) return;
        var orig = Proto.prototype.getParameter;
        var wrapped = function(p){
          if (p === 37445) return PROFILE.vendor;
          if (p === 37446) return PROFILE.renderer;
          return orig.apply(this, arguments);
        };
        wrapped.__apex = true;
        Proto.prototype.getParameter = wrapped;
      };
      patchGL(window.WebGLRenderingContext);
      patchGL(window.WebGL2RenderingContext);
    } catch(e){}
    try {
      if (window.CanvasRenderingContext2D && !window.CanvasRenderingContext2D.prototype.getImageData.__apex){
        var origG = window.CanvasRenderingContext2D.prototype.getImageData;
        var wrappedG = function(x,y,w,h){
          var d = origG.call(this,x,y,w,h);
          var step = Math.max(4, Math.floor(d.data.length/1200)*4);
          for (var i=0; i<d.data.length; i+=step){
            d.data[i] = Math.max(0, Math.min(255, Math.round(d.data[i] + (noise()*3 - 1.5))));
            d.data[i+1] = Math.max(0, Math.min(255, Math.round(d.data[i+1] + (noise()*3 - 1.5))));
            d.data[i+2] = Math.max(0, Math.min(255, Math.round(d.data[i+2] + (noise()*3 - 1.5))));
          }
          return d;
        };
        wrappedG.__apex = true;
        window.CanvasRenderingContext2D.prototype.getImageData = wrappedG;
      }
    } catch(e){}
    try {
      if (window.RTCPeerConnection && !window.RTCPeerConnection.prototype.__apex){
        window.RTCPeerConnection.prototype.__apex = true;
        var clean = function(desc){
          if (!desc || !desc.sdp) return desc;
          var sdp = desc.sdp.replace(/c=IN IP4 ([\d.]+)/g, "c=IN IP4 127.0.0.1");
          if (window.RTCSessionDescription) return new RTCSessionDescription({ type: desc.type, sdp: sdp });
          return { type: desc.type, sdp: sdp };
        };
        var oO = window.RTCPeerConnection.prototype.createOffer;
        window.RTCPeerConnection.prototype.createOffer = function(){ return oO.apply(this, arguments).then(clean); };
        var oA = window.RTCPeerConnection.prototype.createAnswer;
        window.RTCPeerConnection.prototype.createAnswer = function(){ return oA.apply(this, arguments).then(clean); };
      }
    } catch(e){}
    try {
      Object.defineProperty(navigator, "connection", { get: function(){ return { effectiveType:"4g", roundTripTime: 50 + Math.random()*20, downlink: 10 + Math.random()*5, saveData: false }; }, configurable: true });
    } catch(e){}
    try { mask(navigator, { doNotTrack: "1" }); } catch(e){}
    try {
      window.__webdriver_evaluate = false; window.__selenium_evaluate = false; window.__driver_evaluate = false;
      window.__webdriver_script_fn = false; window.__fxdriver_evaluate = false; window.__webdriver_script_func = false;
    } catch(e){}
    try {
      if (window.performance && !window.performance.now.__apex){
        var oN = window.performance.now.bind(window.performance);
        var wN = function(){ return oN() + (noise()*8 - 4); };
        wN.__apex = true; window.performance.now = wN;
      }
    } catch(e){}
    try {
      if (window.requestAnimationFrame && !window.requestAnimationFrame.__apex){
        var oR = window.requestAnimationFrame;
        var wR = function(cb){ return oR(function(t){ cb(t + (noise()*8 - 4)); }); };
        wR.__apex = true; window.requestAnimationFrame = wR;
      }
    } catch(e){}
    try {
      if (window.chrome && window.chrome.runtime){ window.chrome.runtime = undefined; }
    } catch(e){}
  } catch(e){}
})();
"""

# ═══════════════════════════════════════════════════════════════════════
# AUTOMATION JS — skip-only, never submits phone
# ═══════════════════════════════════════════════════════════════════════

AUTOMATION_JS = r"""
(function(){
  try {
    if (window.__apex_automation_applied) return;
    window.__apex_automation_applied = true;
    var state = window.__apex_state = window.__apex_state || {
      step: "init", phoneNeeded: false, phoneSubmitted: false, done: false,
      error: null, email: null, emailCodeRequired: false, recoveryUsed: false
    };
    window.__apex_busy_until = window.__apex_busy_until || 0;

    var getData = function(){ return window.__apex_signup_data || {}; };
    var q = function(s){ try { return document.querySelector(s); } catch(e){ return null; } };
    var qa = function(s){ try { return Array.prototype.slice.call(document.querySelectorAll(s)); } catch(e){ return []; } };
    var vis = function(el){
      if (!el) return false;
      try {
        var r = el.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) return false;
        var st = window.getComputedStyle(el);
        if (st.display === "none" || st.visibility === "hidden") return false;
        if (parseFloat(st.opacity) === 0) return false;
        return true;
      } catch(e){ return false; }
    };
    var textOf = function(el){ return ((el && el.textContent) || "").replace(/\s+/g, " ").trim(); };
    var bodyText = function(){ return ((document.body && document.body.innerText) || "").toLowerCase(); };
    var setInput = function(el, val){
      if (!el) return false;
      try {
        el.focus();
        var proto = el.tagName === "TEXTAREA" ? window.HTMLTextAreaElement.prototype : window.HTMLInputElement.prototype;
        var setter = Object.getOwnPropertyDescriptor(proto, "value").set;
        setter.call(el, val);
        el.dispatchEvent(new Event("input", { bubbles: true }));
        el.dispatchEvent(new Event("change", { bubbles: true }));
        el.dispatchEvent(new Event("blur", { bubbles: true }));
        return true;
      } catch(e){
        try { el.value = val; el.dispatchEvent(new Event("input", { bubbles: true })); return true; } catch(e2){ return false; }
      }
    };
    var clickEl = function(el){
      if (!el) return false;
      try { el.scrollIntoView({ block: "center" }); } catch(e){}
      try { el.click(); return true; } catch(e){ return false; }
    };
    var clickByText = function(phrases){
      var els = qa('button, a, span, div[role="button"], [jsname]');
      for (var i = 0; i < els.length; i++){
        var el = els[i];
        if (!vis(el)) continue;
        var t = textOf(el).toLowerCase();
        if (!t || t.length > 90) continue;
        for (var j = 0; j < phrases.length; j++){
          if (t.indexOf(phrases[j]) !== -1){
            var target = el;
            try { target = el.closest('button, a, [role="button"]') || el; } catch(e){}
            if (vis(target) && clickEl(target)) return true;
          }
        }
      }
      return false;
    };
    var clickNext = function(){
      var ids = ['#accountDetailsNext','#birthdayNext','#usernameNext','#createpasswordNext','#recoveryNext','#termsofserviceNext','#verifyemailNext','#codeNext'];
      for (var i = 0; i < ids.length; i++){
        var el = q(ids[i]);
        if (el && vis(el)) { if (clickEl(el)) return true; }
      }
      var btns = qa('button[type="submit"], button[jsname="V67aGc"], [role="button"][jsname="V67aGc"]');
      for (var k = 0; k < btns.length; k++){
        var b = btns[k];
        if (!vis(b)) continue;
        var t = textOf(b).toLowerCase();
        if (t.indexOf("next") !== -1 || t.indexOf("create") !== -1 || t.indexOf("agree") !== -1 || t.indexOf("continue") !== -1){
          if (clickEl(b)) return true;
        }
      }
      return false;
    };
    var isDone = function(){
      var u = window.location.href || "";
      if (u.indexOf("myaccount.google.com") !== -1) return true;
      if (u.indexOf("signup/success") !== -1) return true;
      var bt = bodyText();
      if (bt.indexOf("welcome,") !== -1 || bt.indexOf("your new account is ready") !== -1) return true;
      return false;
    };
    var isName = function(){ var f = q('#firstName, input[name="firstName"]'); return !!(f && vis(f)); };
    var isBirthday = function(){ var d = q('#day, input[name="day"]'); var y = q('#year, input[name="year"]'); return !!((d && vis(d)) || (y && vis(y))); };
    var isUsername = function(){ var u = q('input[name="Username"], #username'); return !!(u && vis(u)); };
    var isPassword = function(){ var p = q('#Passwd, input[name="Passwd"], input[type="password"]'); return !!(p && vis(p)); };
    var isPhone = function(){
      var p = q('#phoneNumberId, input[name="phoneNumber"], input[type="tel"], input[aria-label*="phone" i]');
      return !!(p && vis(p));
    };
    var isEmailField = function(){
      var e = q('input[type="email"], input[name="recovery"], input[name="email"], #recovery');
      return !!(e && vis(e));
    };
    var isCode = function(){
      var c = q('input[name="code"], #code, input[autocomplete="one-time-code"]');
      if (c && vis(c)) return true;
      var bt = bodyText();
      if (bt.indexOf("enter the code") !== -1 || bt.indexOf("verification code") !== -1){
        var t = q('input[type="text"], input[type="number"]');
        if (t && vis(t)) return true;
      }
      return false;
    };
    var isTerms = function(){
      var n = q('#termsofserviceNext');
      if (n && vis(n)) return true;
      var cbs = qa('input[type="checkbox"]');
      if (!cbs.length) return false;
      var bt = bodyText();
      if (bt.indexOf("terms of service") !== -1 || bt.indexOf("i agree") !== -1) return true;
      return false;
    };
    var isPersonal = function(){
      if (isName() || isBirthday() || isUsername() || isPassword()) return false;
      var bt = bodyText();
      return (bt.indexOf("personal use") !== -1 && bt.indexOf("for work") !== -1);
    };
    var fixUsername = function(){
      var d = getData();
      state._userTries = (state._userTries || 0) + 1;
      if (state._userTries > 4) return false;
      var base = d.baseUsername || ((d.username || "user").replace(/[0-9]+$/g, ""));
      base = base.replace(/[^a-z0-9.]/gi, "");
      if (!base) base = "user";
      var u = base + String(Math.floor(1000 + Math.random() * 9000));
      d.username = u;
      d.email = u + "@gmail.com";
      window.__apex_signup_data = d;
      var el = q('input[name="Username"], #username');
      setInput(el, u);
      window.__apex_busy_until = Date.now() + 1400;
      setTimeout(function(){ clickNext(); }, 800);
      return true;
    };

    var doPersonal = function(){
      state.step = "personal";
      if (!clickByText(["personal use", "for my personal use"])) { clickNext(); }
      window.__apex_busy_until = Date.now() + 1500;
    };
    var doName = function(){
      state.step = "name";
      var d = getData();
      setInput(q('#firstName, input[name="firstName"]'), d.firstName || "James");
      setInput(q('#lastName, input[name="lastName"]'), d.lastName || "Smith");
      window.__apex_busy_until = Date.now() + 1700;
      setTimeout(function(){ clickNext(); }, 900 + Math.random() * 400);
    };
    var doBirthday = function(){
      state.step = "birthday";
      var d = getData();
      var day = d.birthDay || 15;
      var month = d.birthMonth || 6;
      var year = d.birthYear || 1995;
      var months = ["January","February","March","April","May","June","July","August","September","October","November","December"];
      var mname = months[Math.max(0, Math.min(11, month - 1))];
      setInput(q('#day, input[name="day"]'), String(day));
      setInput(q('#year, input[name="year"]'), String(year));
      (function(){
        var sel = q('select#month, select[name="month"]');
        if (sel){
          try { sel.value = String(month); sel.dispatchEvent(new Event("change", { bubbles: true })); } catch(e){}
          if (String(sel.value) !== String(month) && sel.value !== mname) {
            try { sel.selectedIndex = month - 1; sel.dispatchEvent(new Event("change", { bubbles: true })); } catch(e){}
          }
          return;
        }
        var trig = q('#month, [jsname="LwH6nd"]');
        if (trig && vis(trig)){
          clickEl(trig);
          setTimeout(function(){
            var opts = qa('[role="option"], li[role="option"]');
            for (var i = 0; i < opts.length; i++){
              var t = textOf(opts[i]);
              if (t === mname || t.toLowerCase() === mname.toLowerCase() || t === String(month)) { clickEl(opts[i]); break; }
            }
          }, 450);
        }
      })();
      setTimeout(function(){
        var want = (d.gender === "female") ? "female" : "male";
        var gsel = q('select#gender, select[name="gender"]');
        if (gsel){
          try { gsel.value = want; gsel.dispatchEvent(new Event("change", { bubbles: true })); } catch(e){}
          return;
        }
        var gtr = q('#gender, [jsname="LwH6nd"]');
        if (gtr && vis(gtr)){
          clickEl(gtr);
          setTimeout(function(){
            var opts = qa('[role="option"]');
            for (var i = 0; i < opts.length; i++){
              var t = textOf(opts[i]).toLowerCase();
              if (t === want) { clickEl(opts[i]); break; }
            }
          }, 450);
        }
      }, 650);
      window.__apex_busy_until = Date.now() + 2700;
      setTimeout(function(){ clickNext(); }, 1900 + Math.random() * 500);
    };
    var doUsername = function(){
      state.step = "username";
      var d = getData();
      setInput(q('input[name="Username"], #username'), d.username || "user1234");
      window.__apex_busy_until = Date.now() + 1600;
      setTimeout(function(){ clickNext(); }, 800 + Math.random() * 400);
    };
    var doPassword = function(){
      state.step = "password";
      var d = getData();
      setInput(q('#Passwd, input[name="Passwd"]'), d.password || "Str0ng!Pass123");
      setInput(q('#confirm-passwd, input[name="ConfirmPasswd"]'), d.password || "Str0ng!Pass123");
      window.__apex_busy_until = Date.now() + 1600;
      setTimeout(function(){ clickNext(); }, 800 + Math.random() * 400);
    };
    var doRecovery = function(){
      state.step = "recovery";
      var d = getData();
      var email = d.recoveryEmail || "";
      if (!email) {
        if (clickByText(["skip", "try another way", "use my current email", "i don't have"])) {
          window.__apex_busy_until = Date.now() + 1800;
          return;
        }
        state.step = "error";
        state.error = "no_recovery_email";
        return;
      }
      var el = q('input[type="email"], input[name="recovery"], input[name="email"], #recovery');
      setInput(el, email);
      state.recoveryUsed = true;
      window.__apex_busy_until = Date.now() + 1800;
      setTimeout(function(){ clickNext(); }, 900 + Math.random() * 400);
    };
    var doCode = function(){
      state.step = "email_code";
      state.emailCodeRequired = true;
      var code = window.__apex_email_code;
      if (!code) return;
      if (state._lastCode === code) {
        var bt = bodyText();
        if ((bt.indexOf("incorrect") !== -1 || bt.indexOf("wrong code") !== -1 || bt.indexOf("invalid code") !== -1) && !state._codeErrorShown) {
          state._codeErrorShown = true;
          state.error = "code_incorrect";
        }
        return;
      }
      var c = q('input[name="code"], #code, input[autocomplete="one-time-code"]');
      if (c) {
        setInput(c, String(code));
        state._lastCode = code;
        state._codeErrorShown = false;
        state.error = null;
        state._codeSent = true;
        window.__apex_busy_until = Date.now() + 1600;
        setTimeout(function(){ clickNext(); }, 700);
      }
    };
    var doTerms = function(){
      state.step = "terms";
      var cbs = qa('input[type="checkbox"]');
      for (var i = 0; i < cbs.length; i++){
        try {
          if (!cbs[i].checked){
            cbs[i].click();
            cbs[i].dispatchEvent(new Event("change", { bubbles: true }));
          }
        } catch(e){}
      }
      window.__apex_busy_until = Date.now() + 1700;
      setTimeout(function(){ clickNext(); }, 900 + Math.random() * 400);
    };
    var doPhone = function(){
      state.step = "phone";
      if (!state._phoneStarted){
        state._phoneStarted = Date.now();
        state._phoneTries = 0;
      }
      state._phoneTries = (state._phoneTries || 0) + 1;
      if (clickByText(["use my current email address", "use your current email address", "use existing email", "use my current email", "try another way", "skip"])){
        window.__apex_busy_until = Date.now() + 2000;
        return;
      }
      if (Date.now() - state._phoneStarted > 9000 || state._phoneTries > 8){
        state.step = "phone_blocked";
        state.phoneNeeded = true;
        state.error = "phone_required_no_skip";
      } else {
        window.__apex_busy_until = Date.now() + 900;
      }
    };

    var tick = function(){
      try {
        var now = Date.now();
        if (now < (window.__apex_busy_until || 0)) return;
        if (state.done) return;
        if (isDone()){
          state.done = true;
          state.step = "done";
          var dd = getData();
          state.email = dd.email || state.email || null;
          return;
        }
        if (isCode()){ doCode(); return; }
        if (isPhone() && !isEmailField()){ doPhone(); return; }
        if (isUsername() && state.step === "username"){
          var bt = bodyText();
          if (bt.indexOf("that username is taken") !== -1 || bt.indexOf("username isn't available") !== -1 || bt.indexOf("username is already taken") !== -1 || bt.indexOf("already in use") !== -1){
            if (fixUsername()) return;
            state.error = "username_taken"; state.step = "error"; return;
          }
        }
        if (isEmailField() && !isName() && !isUsername() && !isPassword()){ doRecovery(); return; }
        if (isTerms() && !isPassword() && !isUsername() && !isBirthday() && !isName()){ doTerms(); return; }
        if (isPassword()){ doPassword(); return; }
        if (isUsername()){ doUsername(); return; }
        if (isBirthday()){ doBirthday(); return; }
        if (isName()){ doName(); return; }
        if (isPersonal()){ doPersonal(); return; }
        var bt2 = bodyText();
        if (bt2.indexOf("couldn't create") !== -1 || bt2.indexOf("something went wrong") !== -1){
          state.step = "error"; state.error = "google_error"; return;
        }
        if (!state.step || state.step === "init") state.step = "waiting";
      } catch(e){
        state.step = "exception"; state.error = String(e).slice(0, 180);
      }
    };
    setInterval(tick, 800);
    tick();
  } catch(e){
    try { window.__apex_state = { step: "fatal", error: String(e).slice(0, 200) }; } catch(e2){}
  }
})();
"""

POLL_CHECK_JS = r"""
(function(){
  try {
    var st = window.__apex_state || { step: "none" };
    var out = { inj: !!window.__apex_stealth_applied, st: st };
    if (window.__apex_fatal && !st.error) { st.error = window.__apex_fatal; }
    return JSON.stringify(out);
  } catch(e){
    return '{"inj":false,"st":{"step":"poll_error"}}';
  }
})();
"""

def parse_state_value(v):
    if v is None:
        return {}
    s = str(v).strip()
    if s in ("", "null", "undefined"):
        return {}
    try:
        obj = json.loads(s)
    except Exception:
        return {}
    if isinstance(obj, str):
        try:
            obj = json.loads(obj)
        except Exception:
            return {}
    return obj if isinstance(obj, dict) else {}

# ═══════════════════════════════════════════════════════════════════════
# ANDROID BRIDGE
# ═══════════════════════════════════════════════════════════════════════

if ANDROID:
    class JsValueCallback(PythonJavaClass):
        __javainterfaces__ = ["android/webkit/ValueCallback"]
        __javacontext__ = "app"

        def __init__(self, cb):
            super().__init__()
            self._cb = cb

        @java_method("(Ljava/lang/Object;)V")
        def onReceiveValue(self, value):
            try:
                self._cb(str(value) if value is not None else "")
            except Exception:
                pass

    class JavaRunnable(PythonJavaClass):
        __javainterfaces__ = ["java/lang/Runnable"]
        __javacontext__ = "app"

        def __init__(self, cb=None):
            super().__init__()
            self._cb = cb

        @java_method("()V")
        def run(self):
            if self._cb:
                try:
                    self._cb()
                except Exception:
                    pass

    class DialogClickListener(PythonJavaClass):
        __javainterfaces__ = ["android/content/DialogInterface$OnClickListener"]
        __javacontext__ = "app"

        def __init__(self, cb):
            super().__init__()
            self._cb = cb

        @java_method("(Landroid/content/DialogInterface;I)V")
        def onClick(self, dialog, which):
            try:
                self._cb()
            except Exception:
                pass
else:
    JsValueCallback = JavaRunnable = DialogClickListener = None

def get_activity():
    if not ANDROID:
        return None
    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    return PythonActivity.mActivity

# ═══════════════════════════════════════════════════════════════════════
# WEBVIEW CONTROLLER
# ═══════════════════════════════════════════════════════════════════════

class WebViewCtl:
    def __init__(self):
        self.webview = None
        self.cbs = deque(maxlen=64)

    def create(self):
        if not ANDROID or self.webview is not None:
            return self.webview
        activity = get_activity()
        WebView = autoclass("android.webkit.WebView")
        WebSettings = autoclass("android.webkit.WebSettings")
        WebViewClient = autoclass("android.webkit.WebViewClient")
        MarginLayoutParams = autoclass("android.view.ViewGroup$MarginLayoutParams")
        AndroidColor = autoclass("android.graphics.Color")

        wv = WebView(activity)
        wv.setBackgroundColor(AndroidColor.BLACK)
        settings = wv.getSettings()
        settings.setJavaScriptEnabled(True)
        settings.setDomStorageEnabled(True)
        settings.setDatabaseEnabled(True)
        settings.setAllowFileAccess(True)
        settings.setAllowContentAccess(True)
        settings.setLoadWithOverviewMode(True)
        settings.setUseWideViewPort(True)
        settings.setSupportZoom(False)
        settings.setBuiltInZoomControls(False)
        settings.setMediaPlaybackRequiresUserGesture(False)
        settings.setUserAgentString(
            "Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Mobile Safari/537.36"
        )
        try:
            settings.setMixedContentMode(0)
        except Exception:
            pass
        try:
            wv.setWebContentsDebuggingEnabled(False)
        except Exception:
            pass
        wv.setWebViewClient(WebViewClient())

        content = activity.findViewById(0x01020002)
        if content is None:
            content = activity.getWindow().getDecorView()
        dm = activity.getResources().getDisplayMetrics()
        density = float(dm.density)
        top_px = int(dp(56) * density)
        lp = MarginLayoutParams(-1, -1)
        lp.setMargins(0, top_px, 0, 0)
        content.addView(wv, lp)

        self.webview = wv
        return wv

    def clear_session(self):
        if not ANDROID or self.webview is None:
            return
        try:
            CookieManager = autoclass("android.webkit.CookieManager")
            cm = CookieManager.getInstance()
            cb = JsValueCallback(lambda v: None)
            self.cbs.append(cb)
            cm.removeAllCookies(cb)
            cm.flush()
        except Exception:
            pass
        try:
            WebStorage = autoclass("android.webkit.WebStorage")
            WebStorage.getInstance().deleteAllData()
        except Exception:
            pass
        try:
            self.webview.clearCache(True)
            self.webview.clearHistory()
            self.webview.clearFormData()
        except Exception:
            pass

    def load_url(self, url):
        if self.webview is not None:
            try:
                self.webview.loadUrl(url)
            except Exception:
                pass

    def eval_js(self, js, cb=None):
        if not ANDROID or self.webview is None:
            if cb:
                cb("")
            return
        try:
            cb_obj = JsValueCallback(cb or (lambda v: None))
            self.cbs.append(cb_obj)
            self.webview.evaluateJavascript(js, cb_obj)
        except Exception:
            if cb:
                cb("")

    def destroy(self):
        if self.webview is not None:
            try:
                parent = self.webview.getParent()
                if parent is not None:
                    parent.removeView(self.webview)
            except Exception:
                pass
            try:
                self.webview.destroy()
            except Exception:
                pass
            self.webview = None
        self.cbs.clear()

def _get_proxy_executor(activity):
    try:
        return activity.getMainExecutor()
    except Exception:
        pass
    try:
        Executors = autoclass("java.util.concurrent.Executors")
        return Executors.newSingleThreadExecutor()
    except Exception:
        return None

def apply_webview_proxy(port):
    global _PROXY_RUNNABLE
    if not ANDROID:
        return "desktop"
    activity = get_activity()
    mode = "none"
    try:
        PC = autoclass("androidx.webkit.ProxyController")
        PConfig = autoclass("androidx.webkit.ProxyConfig")
        builder = PConfig.Builder()
        builder.addProxyRule(f"127.0.0.1:{port}")
        builder.addDirect("localhost")
        builder.addDirect("127.0.0.1")
        cfg = builder.build()
        pc = PC.getInstance()
        runnable = JavaRunnable(lambda: None)
        _PROXY_RUNNABLE = runnable
        try:
            pc.setProxyOverride(cfg, runnable)
        except Exception:
            executor = _get_proxy_executor(activity)
            pc.setProxyOverride(cfg, executor, runnable)
        mode = "androidx"
    except Exception:
        mode = "none"
    try:
        System = autoclass("java.lang.System")
        System.setProperty("http.proxyHost", "127.0.0.1")
        System.setProperty("http.proxyPort", str(port))
        System.setProperty("https.proxyHost", "127.0.0.1")
        System.setProperty("https.proxyPort", str(port))
        System.setProperty("http.nonProxyHosts", "localhost|127.0.0.1")
        if mode == "none":
            mode = "system"
    except Exception:
        pass
    return mode

def clear_webview_proxy():
    global _CLEAR_RUNNABLE
    if not ANDROID:
        return
    try:
        PC = autoclass("androidx.webkit.ProxyController")
        pc = PC.getInstance()
        runnable = JavaRunnable(lambda: None)
        _CLEAR_RUNNABLE = runnable
        try:
            pc.clearProxyOverride(runnable)
        except Exception:
            executor = _get_proxy_executor(get_activity())
            pc.clearProxyOverride(executor, runnable)
    except Exception:
        pass

# ═══════════════════════════════════════════════════════════════════════
# UI WIDGETS
# ═══════════════════════════════════════════════════════════════════════

def make_bg_texture(w=140, h=280):
    tex = Texture.create(size=(w, h), colorfmt="rgba")
    buf = bytearray(w * h * 4)
    for y in range(h):
        fy = y / (h - 1)
        for x in range(w):
            fx = x / (w - 1)
            r, g, b = 0.020, 0.015, 0.045
            dx = fx - 0.5
            dy = fy - 0.05
            d = dx * dx * 0.8 + dy * dy * 2.4
            glow = max(0.0, 1.0 - d * 2.0)
            r += 0.28 * glow
            g += 0.09 * glow
            b += 0.58 * glow
            if abs(fy - 0.19) < 0.007:
                r += 0.38
                g += 0.22
                b += 0.62
            if ((x * 7 + y * 13) % 97 == 0) and fy > 0.32:
                r += 0.10
                g += 0.07
                b += 0.22
            v = 0.62 + 0.38 * min(1.0, (fx * (1 - fx) * 4) * (fy * (1 - fy) * 4) * 3)
            r *= v
            g *= v
            b *= v
            i = (y * w + x) * 4
            buf[i] = int(max(0, min(1, r)) * 255)
            buf[i + 1] = int(max(0, min(1, g)) * 255)
            buf[i + 2] = int(max(0, min(1, b)) * 255)
            buf[i + 3] = 255
    tex.blit_buffer(bytes(buf), colorfmt="rgba", bufferfmt="ubyte")
    tex.flip_vertical()
    return tex

class CardBox(BoxLayout):
    def __init__(self, bg=PANEL, border=VIOLET_LINE, radius=dp(18), **kw):
        super().__init__(**kw)
        self._radius = radius
        with self.canvas.before:
            Color(*bg)
            self._rr = RoundedRectangle(radius=[radius, radius, radius, radius])
            Color(*border)
            self._ln = Line(width=1.1)
        self.bind(pos=self._upd, size=self._upd)
        self._upd()

    def _upd(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size
        r = self._radius
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, r, r, r, r)

class PillButton(Button):
    def __init__(self, bg=(0.40, 0.22, 0.78, 1), border=(0.72, 0.52, 1.0, 0.85), radius=dp(24), **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.bg = bg
        self.border = border
        self.radius = radius
        with self.canvas.before:
            self._c = Color(*bg)
            self._rr = RoundedRectangle(radius=[radius, radius, radius, radius])
            self._bc = Color(*border)
            self._ln = Line(width=1.15)
        self.bind(pos=self._u, size=self._u, state=self._st, disabled=self._st)

    def _u(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size
        r = self.radius
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, r, r, r, r)

    def _st(self, *a):
        if self.disabled or self.state == "down":
            self._c.rgba = (self.bg[0] * 0.55, self.bg[1] * 0.55, self.bg[2] * 0.55, self.bg[3])
        else:
            self._c.rgba = self.bg

class CircleButton(Button):
    def __init__(self, label_text, color, **kw):
        super().__init__(text=label_text, **kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = WHITE
        self.font_size = sp(16)
        self.bold = True
        self._base_color = color
        with self.canvas.before:
            self._c = Color(*color)
            self._el = Ellipse()
            self._c2 = Color(1, 1, 1, 0.25)
            self._ln = Line(width=1.2)
        self.bind(pos=self._u, size=self._u, state=self._st)

    def _u(self, *a):
        self._el.pos = self.pos
        self._el.size = self.size
        self._ln.circle = (self.center_x, self.center_y, min(self.width, self.height) * 0.5)

    def _st(self, *a):
        if self.state == "down":
            self._c.rgba = (self._base_color[0] * 0.65,
                            self._base_color[1] * 0.65,
                            self._base_color[2] * 0.65,
                            self._base_color[3])
        else:
            self._c.rgba = self._base_color

class RingPower(RelativeLayout):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.connected = False
        self.angle = 0
        self._ev = None
        with self.canvas:
            self._cols = []
            self._ells = []
            for i in range(5):
                self._cols.append(Color(0.55, 0.30, 0.95, 0.05 + 0.035 * i))
                self._ells.append(Ellipse())
            self._acol = Color(0.65, 0.42, 1.0, 0.75)
            self._arc = Line(width=dp(2.2))
            self._arc2 = Line(width=dp(2.0))
            self._icol = Color(0.96, 0.95, 1.0, 1)
            self._ipower = Line(width=dp(3.2))
            self._iline = Line(width=dp(3.2))
        self.bind(pos=self._layout, size=self._layout)
        self._layout()

    def _layout(self, *a):
        cx, cy = self.center_x, self.center_y
        R = min(self.width, self.height) * 0.5
        for i, e in enumerate(self._ells):
            r = R * (0.97 - 0.145 * i)
            e.pos = (cx - r, cy - r)
            e.size = (r * 2, r * 2)
        ri = R * 0.30
        self._ipower.circle = (cx, cy, ri, -55, 235)
        self._iline.points = [cx, cy + ri * 0.15, cx, cy + ri * 1.32]
        self._update_arc()

    def _update_arc(self):
        cx, cy = self.center_x, self.center_y
        R = min(self.width, self.height) * 0.5 * 0.92
        a0 = self.angle
        a1 = a0 + 120
        pts = []
        for k in range(0, 25):
            a = math.radians(a0 + (a1 - a0) * k / 24.0)
            pts += [cx + R * math.cos(a), cy + R * math.sin(a)]
        self._arc.points = pts
        a0b = a0 + 180
        a1b = a0b + 70
        pts2 = []
        for k in range(0, 17):
            a = math.radians(a0b + (a1b - a0b) * k / 16.0)
            pts2 += [cx + R * 0.82 * math.cos(a), cy + R * 0.82 * math.sin(a)]
        self._arc2.points = pts2

    def set_connected(self, v):
        self.connected = bool(v)
        if self._ev:
            Clock.unschedule(self._ev)
            self._ev = None
        if self.connected:
            self._acol.rgba = (0.25, 0.95, 0.72, 0.95)
            self._ev = Clock.schedule_interval(self._tick, 0.06)
        else:
            self._acol.rgba = (0.65, 0.42, 1.0, 0.75)

    def _tick(self, dt):
        self.angle = (self.angle + 5) % 360
        self._update_arc()

class LogoWidget(RelativeLayout):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._img = None
        for path in ("assets/logo.png", "logo.png", "assets/apex_logo.png"):
            if os.path.exists(path):
                self._img = Image(source=path, allow_stretch=True, keep_ratio=True)
                self.add_widget(self._img)
                break
        if self._img:
            self.bind(pos=self._lay_img, size=self._lay_img)
            self._lay_img()
            return
        with self.canvas:
            self._c0 = Color(0.55, 0.30, 0.95, 0.16)
            self._e0 = Ellipse()
            self._c1 = Color(0.72, 0.48, 1.0, 0.55)
            self._l1 = Line(width=dp(2.2))
            self._c2 = Color(0.72, 0.48, 1.0, 0.45)
            self._l2 = Line(width=dp(2.0))
            self._c3 = Color(0.98, 0.97, 1.0, 0.96)
            self._tri = Line(width=dp(2.6), close=True)
            self._wing = Line(width=dp(2.2), close=True)
            self._wing2 = Line(width=dp(2.2), close=True)
        self.bind(pos=self._u, size=self._u)
        self._u()

    def _lay_img(self, *a):
        if not self._img:
            return
        w = self.width * 0.85
        h = self.height * 0.85
        self._img.size = (w, h)
        self._img.pos = (self.center_x - w / 2, self.center_y - h / 2)

    def _u(self, *a):
        if self._img:
            self._lay_img()
            return
        cx, cy = self.center_x, self.center_y
        R = min(self.width, self.height) * 0.46
        self._e0.pos = (cx - R * 1.1, cy - R * 1.1)
        self._e0.size = (R * 2.2, R * 2.2)
        self._l1.circle = (cx, cy, R * 0.98)
        self._l2.circle = (cx, cy, R * 0.82)
        s = R * 0.62
        self._tri.points = [cx - s * 0.9, cy + s * 0.5, cx, cy - s * 0.75, cx + s * 0.9, cy + s * 0.5]
        self._wing.points = [cx - s * 1.5, cy + s * 0.7, cx - s * 0.65, cy + s * 0.05, cx - s * 0.8, cy + s * 0.9]
        self._wing2.points = [cx + s * 1.5, cy + s * 0.7, cx + s * 0.65, cy + s * 0.05, cx + s * 0.8, cy + s * 0.9]

class NavItem(Button):
    def __init__(self, label_text, **kw):
        super().__init__(text=label_text, **kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = MUTED
        self.font_size = sp(11)
        with self.canvas.after:
            self._uc = Color(0.78, 0.52, 1.0, 0)
            self._ul = Ellipse()
        self.bind(pos=self._u, size=self._u)

    def _u(self, *a):
        w = dp(20)
        h = dp(3.5)
        self._ul.pos = (self.center_x - w / 2, self.y + dp(8))
        self._ul.size = (w, h)

    def set_active(self, active):
        if active:
            self.color = PURPLE2
            self._uc.rgba = (0.78, 0.52, 1.0, 1)
        else:
            self.color = MUTED
            self._uc.rgba = (0.78, 0.52, 1.0, 0)

class NavBar(BoxLayout):
    def __init__(self, on_select, **kw):
        super().__init__(orientation="horizontal", **kw)
        self._items = {}
        with self.canvas.before:
            Color(0.045, 0.038, 0.075, 0.98)
            self._rr = RoundedRectangle(radius=[dp(26), dp(26), dp(26), dp(26)])
            Color(0.46, 0.28, 0.82, 0.75)
            self._ln = Line(width=1.2)
        self.bind(pos=self._u, size=self._u)
        for name, label in (("home", "Home"), ("auto", "Auto"), ("vpn", "VPN"), ("profile", "Profile")):
            it = NavItem(label)
            it.bind(on_press=lambda *a, n=name: on_select(n))
            self._items[name] = it
            self.add_widget(it)
        self.set_active("home")

    def _u(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size
        r = dp(26)
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, r, r, r, r)

    def set_active(self, name):
        for k, v in self._items.items():
            v.set_active(k == name)

    def set_enabled(self, enabled):
        for v in self._items.values():
            v.disabled = not enabled

class TopBar(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="horizontal", padding=(dp(10), dp(8)), spacing=dp(8), **kw)
        self._old_cb = None
        with self.canvas.before:
            Color(0.06, 0.048, 0.10, 0.98)
            self._rr = RoundedRectangle(radius=[0, 0, 0, 0])
            Color(0.55, 0.33, 0.98, 0.7)
            self._ln = Line(width=1.1)
        self.bind(pos=self._u, size=self._u)
        self.btn = PillButton(text="CLOSE", size_hint=(None, 1), width=dp(86), font_size=sp(12))
        self.btn.disabled = True
        self.add_widget(self.btn)
        self.status = Label(text="", color=WHITE, font_size=sp(12), halign="left", valign="middle")
        self.status.bind(size=lambda *a: setattr(self.status, "text_size", (self.status.width, None)))
        self.add_widget(self.status)
        self.opacity = 0
        self.disabled = True

    def _u(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, 0, 0, 0, 0)

    def set_active(self, text, button_text, callback):
        def _set(dt):
            self.status.text = text
            self.btn.text = button_text
            if self._old_cb is not None:
                try:
                    self.btn.unbind(on_press=self._old_cb)
                except Exception:
                    pass
            self._old_cb = callback
            self.btn.bind(on_press=callback)
            self.btn.disabled = False
            self.opacity = 1
        Clock.schedule_once(_set, 0)

    def set_inactive(self):
        def _set(dt):
            self.btn.disabled = True
            self.opacity = 0
        Clock.schedule_once(_set, 0)

class MenuItem(Button):
    def __init__(self, label_text, **kw):
        super().__init__(text=label_text, **kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = WHITE
        self.font_size = sp(14)
        self.halign = "left"
        self.valign = "middle"
        self.padding = (dp(14), dp(8))
        with self.canvas.before:
            self._c = Color(0.07, 0.06, 0.12, 0.9)
            self._rr = RoundedRectangle(radius=[dp(12), dp(12), dp(12), dp(12)])
        self.bind(pos=self._u, size=self._u, state=self._st)
        self._u()

    def _u(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size

    def _st(self, *a):
        if self.state == "down":
            self._c.rgba = (0.25, 0.15, 0.45, 0.95)
        else:
            self._c.rgba = (0.07, 0.06, 0.12, 0.9)

class MenuOverlay(FloatLayout):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        self.opacity = 0
        self.disabled = True
        with self.canvas.before:
            self._scrim = Color(0, 0, 0, 0.62)
            self._rect = Rectangle(pos=(0, 0), size=Window.size)
        self.bind(size=self._u)
        self.panel = BoxLayout(orientation="vertical", size_hint=(0.78, 1), pos_hint={"x": 0, "y": 0},
                               padding=(dp(14), dp(24)), spacing=dp(10))
        with self.panel.canvas.before:
            Color(0.035, 0.030, 0.065, 0.99)
            self._prr = RoundedRectangle(radius=[0, dp(26), dp(26), 0])
            Color(0.55, 0.33, 0.98, 0.6)
            self._pln = Line(width=1.2)
        self.panel.bind(pos=self._pu, size=self._pu)
        self.add_widget(self.panel)

        header = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(72),
                         padding=(dp(10), dp(8)), spacing=dp(10))
        self.avatar = Button(text="A", background_normal="", background_color=(0, 0, 0, 0),
                             color=WHITE, size_hint=(None, 1), width=dp(52), font_size=sp(22))
        with self.avatar.canvas.before:
            self._ac = Color(0.35, 0.20, 0.70, 1)
            self._ae = Ellipse()
        self.avatar.bind(pos=self._au, size=self._au)
        header.add_widget(self.avatar)
        col = BoxLayout(orientation="vertical")
        col.add_widget(Label(text="APEX BROWSER", color=WHITE, font_size=sp(14), halign="left"))
        col.add_widget(Label(text="Local Build", color=MUTED, font_size=sp(11), halign="left"))
        header.add_widget(col)
        self.panel.add_widget(header)

        items = [
            ("Dashboard", lambda *a: self._go("auto")),
            ("Proxy Profiles", lambda *a: self._go("vpn")),
            ("Recovery Emails", lambda *a: (self.close(), self.app.open_recovery_modal())),
            ("Accounts Log", lambda *a: (self.close(), self.app.open_accounts_modal())),
            ("App Update", lambda *a: self.app.log(f"{APP_NAME} {APP_VERSION} — local build")),
        ]
        for label, cb in items:
            it = MenuItem(label)
            it.bind(on_press=cb)
            self.panel.add_widget(it)

        spacer = BoxLayout()
        self.panel.add_widget(spacer)
        self.panel.add_widget(Label(text=f"Version {APP_VERSION}", color=MUTED, font_size=sp(11),
                                    size_hint=(1, None), height=dp(24)))

    def _au(self, *a):
        self._ae.pos = self.avatar.pos
        self._ae.size = self.avatar.size

    def _pu(self, *a):
        self._prr.pos = self.panel.pos
        self._prr.size = self.panel.size
        self._pln.rounded_rectangle = (self.panel.x, self.panel.y, self.panel.width, self.panel.height,
                                       0, dp(26), dp(26), 0)

    def _u(self, *a):
        self._rect.pos = (0, 0)
        self._rect.size = Window.size

    def _go(self, screen):
        self.close()
        self.app.go(screen)

    def open(self):
        self.disabled = False
        self.opacity = 1
        self.panel.x = -self.panel.width
        Animation(x=0, d=0.18, t="out_quad").start(self.panel)

    def close(self):
        Animation(x=-self.panel.width, d=0.15, t="in_quad").start(self.panel)
        self.opacity = 0
        self.disabled = True

    def on_touch_down(self, touch):
        if self.disabled:
            return False
        if not self.panel.collide_point(*touch.pos):
            self.close()
            return True
        return super().on_touch_down(touch)

# ═══════════════════════════════════════════════════════════════════════
# SCREENS
# ═══════════════════════════════════════════════════════════════════════

class HomeScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=(dp(16), dp(12), dp(16), dp(96)), spacing=dp(8))
        top = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46))
        self.menu_btn = PillButton(text="MENU", size_hint=(None, 1), width=dp(80), font_size=sp(11))
        self.menu_btn.bind(on_press=lambda *a: App.get_running_app().open_menu())
        top.add_widget(self.menu_btn)
        top.add_widget(BoxLayout())
        self.avatar_btn = Button(text="A", background_normal="", background_color=(0, 0, 0, 0),
                                 color=WHITE, size_hint=(None, 1), width=dp(40), font_size=sp(16))
        with self.avatar_btn.canvas.before:
            self._ac = Color(0.40, 0.22, 0.78, 1)
            self._ae = Ellipse()
        self.avatar_btn.bind(pos=self._au, size=self._au,
                             on_press=lambda *a: App.get_running_app().go("profile"))
        top.add_widget(self.avatar_btn)
        root.add_widget(top)

        root.add_widget(LogoWidget(size_hint=(1, None), height=dp(160)))

        title_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44))
        title_row.add_widget(Label(text="APEX", color=WHITE, font_size=sp(34), bold=True, halign="center"))
        root.add_widget(title_row)
        root.add_widget(Label(text="B  R  O  W  S  E  R", color=PURPLE2, font_size=sp(12),
                              size_hint=(1, None), height=dp(24)))

        search_card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(52),
                              padding=(dp(12), dp(4)), spacing=dp(8))
        search_card.add_widget(Label(text="?", color=PURPLE2, size_hint=(None, 1), width=dp(22),
                                     font_size=sp(16)))
        self.search = TextInput(hint_text="Search or enter URL", multiline=False,
                                background_color=(0, 0, 0, 0), foreground_color=WHITE,
                                hint_text_color=MUTED, cursor_color=PURPLE2, size_hint=(1, 1),
                                font_size=sp(14))
        self.search.bind(on_text_validate=lambda *a: App.get_running_app().open_url(self.search.text))
        search_card.add_widget(self.search)
        root.add_widget(search_card)

        icons = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(64), spacing=dp(10),
                          padding=(dp(4), 0))
        shortcuts = [
            ("F", (0.15, 0.40, 0.92, 1), "https://m.facebook.com"),
            ("Y", (0.92, 0.16, 0.20, 1), "https://m.youtube.com"),
            ("G", (0.16, 0.62, 0.38, 1), "https://www.google.com"),
            ("M", (0.88, 0.22, 0.22, 1), "https://mail.google.com"),
            ("I", (0.72, 0.28, 0.78, 1), "https://www.instagram.com"),
        ]
        for txt, col, url in shortcuts:
            btn = CircleButton(txt, col, size_hint=(1, 1))
            btn.bind(on_press=lambda *a, u=url: App.get_running_app().open_browse(u))
            icons.add_widget(btn)
        root.add_widget(icons)

        root.add_widget(BoxLayout())
        hint = CardBox(orientation="vertical", size_hint=(1, None), height=dp(64), padding=(dp(12), dp(8)))
        hint.add_widget(Label(text="Auto Gmail — rotating residential proxy", color=WHITE, font_size=sp(13),
                              halign="left"))
        hint.add_widget(Label(text="Tap Auto tab to start account creation", color=MUTED, font_size=sp(11),
                              halign="left"))
        root.add_widget(hint)
        self.add_widget(root)

    def _au(self, *a):
        self._ae.pos = self.avatar_btn.pos
        self._ae.size = self.avatar_btn.size

class AutoScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.scroll = ScrollView(size_hint=(1, 1))
        root = BoxLayout(orientation="vertical", padding=(dp(16), dp(12), dp(16), dp(96)),
                         spacing=dp(10), size_hint_y=None)
        root.bind(minimum_height=root.setter("height"))
        root.add_widget(Label(text="Auto Creator", color=WHITE, font_size=sp(22), bold=True,
                              size_hint=(1, None), height=dp(36), halign="left"))

        self.status_card = CardBox(orientation="vertical", size_hint=(1, None), height=dp(110),
                                   padding=(dp(14), dp(10)), spacing=dp(4))
        self.status_lbl = Label(text="Status: idle", color=WHITE, font_size=sp(13), halign="left")
        self.proxy_lbl = Label(text="Proxies: 0", color=MUTED, font_size=sp(12), halign="left")
        self.acc_lbl = Label(text="Accounts created: 0", color=MUTED, font_size=sp(12), halign="left")
        self.rot_lbl = Label(text="Rotation: ON (per attempt)", color=GREEN, font_size=sp(11), halign="left")
        for l in (self.status_lbl, self.proxy_lbl, self.acc_lbl, self.rot_lbl):
            l.bind(size=lambda *a, x=l: setattr(x, "text_size", (x.width, None)))
            self.status_card.add_widget(l)
        root.add_widget(self.status_card)

        rec_card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(56),
                           padding=(dp(12), dp(8)), spacing=dp(8))
        rec_card.add_widget(Label(text="Recovery emails", color=WHITE, font_size=sp(12), halign="left"))
        edit_btn = PillButton(text="EDIT", size_hint=(None, 1), width=dp(76), font_size=sp(11))
        edit_btn.bind(on_press=lambda *a: App.get_running_app().open_recovery_modal())
        rec_card.add_widget(edit_btn)
        root.add_widget(rec_card)

        self.start_btn = PillButton(text="START AUTO CREATE", size_hint=(1, None), height=dp(52),
                                    font_size=sp(14), bg=(0.36, 0.18, 0.72, 1))
        self.start_btn.bind(on_press=lambda *a: App.get_running_app().start_auto())
        root.add_widget(self.start_btn)

        self.stop_btn = PillButton(text="STOP", size_hint=(1, None), height=dp(46),
                                   font_size=sp(13), bg=(0.55, 0.12, 0.20, 1),
                                   border=(0.95, 0.35, 0.45, 0.8))
        self.stop_btn.bind(on_press=lambda *a: App.get_running_app().stop_auto())
        root.add_widget(self.stop_btn)

        log_card = CardBox(orientation="vertical", size_hint=(1, None), height=dp(280),
                           padding=(dp(10), dp(8)))
        self._log_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.log_label = Label(text="", color=(0.75, 0.95, 0.82, 1), font_size=sp(11),
                               halign="left", valign="top", size_hint_y=None, size_hint_x=1)
        self.log_label.bind(width=lambda *a: setattr(self.log_label, "text_size", (self.log_label.width, None)))
        self.log_label.bind(texture_size=lambda *a: setattr(self.log_label, "height", self.log_label.texture_size[1]))
        self._log_scroll.add_widget(self.log_label)
        self._log_scroll.bind(width=lambda inst, w: setattr(self.log_label, "width", w))
        log_card.add_widget(self._log_scroll)
        root.add_widget(log_card)

        self.scroll.add_widget(root)
        self.add_widget(self.scroll)

    def on_enter(self):
        app = App.get_running_app()
        if app:
            app.refresh_auto_ui()

class VpnScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.scroll = ScrollView(size_hint=(1, 1))
        root = BoxLayout(orientation="vertical", padding=(dp(16), dp(12), dp(16), dp(96)),
                         spacing=dp(10), size_hint_y=None)
        root.bind(minimum_height=root.setter("height"))
        header = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(40))
        header.add_widget(Label(text="APEX TUNNEL", color=WHITE, font_size=sp(20), bold=True, halign="left"))
        root.add_widget(header)

        self.ring = RingPower(size_hint=(1, None), height=dp(210))
        self.ring.bind(on_touch_down=self._ring_touch)
        root.add_widget(self.ring)

        status_wrap = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(40))
        status_wrap.add_widget(BoxLayout())
        self.status_pill = CardBox(orientation="horizontal", size_hint=(None, 1), width=dp(240),
                                   padding=(dp(14), dp(6)))
        self.status_lbl = Label(text="Disconnected", color=MUTED, font_size=sp(12))
        self.status_pill.add_widget(self.status_lbl)
        status_wrap.add_widget(self.status_pill)
        status_wrap.add_widget(BoxLayout())
        root.add_widget(status_wrap)

        self.ip_card = CardBox(orientation="vertical", size_hint=(1, None), height=dp(84),
                               padding=(dp(14), dp(8)))
        self.ip_card.bind(on_touch_down=self._ip_touch)
        self.ip_title = Label(text="Real IP — tap for telemetry", color=MUTED, font_size=sp(11), halign="left")
        self.ip_main = Label(text="not connected", color=WHITE, font_size=sp(18), bold=True, halign="left")
        self.ip_sub = Label(text="", color=MUTED, font_size=sp(11), halign="left")
        for l in (self.ip_title, self.ip_main, self.ip_sub):
            l.bind(size=lambda *a, x=l: setattr(x, "text_size", (x.width, None)))
            self.ip_card.add_widget(l)
        root.add_widget(self.ip_card)

        refresh_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44), spacing=dp(8))
        self.refresh_btn = PillButton(text="REFRESH IP", size_hint=(1, 1), font_size=sp(12))
        self.refresh_btn.bind(on_press=lambda *a: App.get_running_app().refresh_telemetry_async())
        refresh_row.add_widget(self.refresh_btn)
        root.add_widget(refresh_row)

        add_card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(66),
                           padding=(dp(12), dp(8)), spacing=dp(8))
        add_card.bind(on_touch_down=self._add_touch)
        add_lbl = BoxLayout(orientation="vertical")
        add_lbl.add_widget(Label(text="Add New Proxy Profile", color=WHITE, font_size=sp(13), halign="left"))
        add_lbl.add_widget(Label(text="SOCKS5 or HTTP, one per line", color=MUTED, font_size=sp(10), halign="left"))
        add_card.add_widget(add_lbl)
        plus = Label(text="+", color=PURPLE2, font_size=sp(22), size_hint=(None, 1), width=dp(30))
        add_card.add_widget(plus)
        root.add_widget(add_card)

        self.list_box = BoxLayout(orientation="vertical", size_hint=(1, None), spacing=dp(8))
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        root.add_widget(self.list_box)

        self.scroll.add_widget(root)
        self.add_widget(self.scroll)

    def on_enter(self):
        app = App.get_running_app()
        if app:
            app.refresh_vpn_ui()

    def _ring_touch(self, instance, touch):
        if instance.collide_point(*touch.pos):
            App.get_running_app().toggle_vpn()
            return True
        return False

    def _ip_touch(self, instance, touch):
        if instance.collide_point(*touch.pos):
            App.get_running_app().show_telemetry_modal()
            return True
        return False

    def _add_touch(self, instance, touch):
        App.get_running_app().open_add_proxy_modal()
        return True

class ProfileScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=(dp(16), dp(12), dp(16), dp(96)), spacing=dp(10))
        root.add_widget(Label(text="Profile", color=WHITE, font_size=sp(22), bold=True,
                              size_hint=(1, None), height=dp(36), halign="left"))
        card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(80),
                       padding=(dp(12), dp(10)), spacing=dp(12))
        avatar = Button(text="A", background_normal="", background_color=(0, 0, 0, 0),
                        color=WHITE, size_hint=(None, 1), width=dp(56), font_size=sp(24))
        with avatar.canvas.before:
            self._ac = Color(0.40, 0.22, 0.78, 1)
            self._ae = Ellipse()
        avatar.bind(pos=self._au, size=self._au)
        self._avatar = avatar
        card.add_widget(avatar)
        col = BoxLayout(orientation="vertical")
        col.add_widget(Label(text="APEX BROWSER", color=WHITE, font_size=sp(15), halign="left"))
        col.add_widget(Label(text="Local Build", color=MUTED, font_size=sp(11), halign="left"))
        card.add_widget(col)
        root.add_widget(card)

        items = [
            ("Recovery Emails", lambda: App.get_running_app().open_recovery_modal()),
            ("Accounts Log", lambda: App.get_running_app().open_accounts_modal()),
            ("Proxy Profiles", lambda: App.get_running_app().go("vpn")),
            ("Auto Dashboard", lambda: App.get_running_app().go("auto")),
        ]
        for label, cb in items:
            b = PillButton(text=label, size_hint=(1, None), height=dp(50), font_size=sp(13),
                           bg=(0.07, 0.06, 0.12, 0.95), border=(0.45, 0.28, 0.82, 0.55))
            b.bind(on_press=lambda *a, f=cb: f())
            root.add_widget(b)

        root.add_widget(BoxLayout())
        root.add_widget(Label(text=f"{APP_NAME} {APP_VERSION}", color=MUTED, font_size=sp(11),
                              size_hint=(1, None), height=dp(24)))
        self.add_widget(root)

    def _au(self, *a):
        self._ae.pos = self._avatar.pos
        self._ae.size = self._avatar.size

# ═══════════════════════════════════════════════════════════════════════
# APP
# ═══════════════════════════════════════════════════════════════════════

class ApexApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.forwarder = None
        self.webview_ctl = WebViewCtl()
        self.proxy_mode = "none"
        self.pool = []
        self.pool_index = 0
        self.selected_proxy = 0
        self.proxy_lock = threading.Lock()
        self.recovery_emails = []
        self.recovery_index = 0
        self.accounts_created = 0
        self.running = False
        self.session_id = 0
        self.current_account = None
        self.account_profile = {}
        self.poll_event = None
        self.poll_inflight = False
        self._poll_inflight_ts = 0.0
        self.last_step = None
        self.telemetry = None
        self.vpn_connected = False
        self.phase = "idle"
        self.log_lines = []
        self._dialog = None
        self._dialog_et = None
        self._dialog_listener = None
        self._tele_labels = None
        self._code_prompted_sid = None
        self._code_prompt_time = 0.0
        self._code_dialog_open = False
        self.data_dir = "."
        self.auto_screen = None
        self.vpn_screen = None
        self.profile_screen = None
        self.home_screen = None

    def build(self):
        Window.clearcolor = BG
        try:
            Window.softinput_mode = "below_target"
        except Exception:
            pass
        self.data_dir = self.user_data_dir or "."
        try:
            os.makedirs(self.data_dir, exist_ok=True)
        except Exception:
            pass
        self.load_settings()
        self.load_proxies()

        self.forwarder = Forwarder()
        port = self.forwarder.start()
        self.proxy_mode = apply_webview_proxy(port)

        root = FloatLayout()
        with root.canvas.before:
            self._bg_col = Color(1, 1, 1, 1)
            self._bg_tex = make_bg_texture()
            self._bg_rect = Rectangle(texture=self._bg_tex, pos=(0, 0), size=Window.size)

        def _resize(*a):
            self._bg_rect.pos = (0, 0)
            self._bg_rect.size = Window.size
        Window.bind(size=_resize)

        self.sm = ScreenManager(transition=NoTransition())
        self.home_screen = HomeScreen(name="home")
        self.auto_screen = AutoScreen(name="auto")
        self.vpn_screen = VpnScreen(name="vpn")
        self.profile_screen = ProfileScreen(name="profile")
        self.sm.add_widget(self.home_screen)
        self.sm.add_widget(self.auto_screen)
        self.sm.add_widget(self.vpn_screen)
        self.sm.add_widget(self.profile_screen)
        root.add_widget(self.sm)

        self.nav = NavBar(on_select=self.go, size_hint=(0.96, None), height=dp(62),
                          pos_hint={"x": 0.02, "y": 0.012})
        root.add_widget(self.nav)

        self.menu = MenuOverlay(self)
        root.add_widget(self.menu)

        self.topbar = TopBar(size_hint=(1, None), height=dp(56), pos_hint={"x": 0, "top": 1})
        root.add_widget(self.topbar)

        self.log(f"{APP_NAME} {APP_VERSION} started")
        self.log(f"forwarder 127.0.0.1:{self.forwarder.port} | proxy mode: {self.proxy_mode}")
        if self.proxy_mode in ("none", "system"):
            self.log("WARNING: WebView proxy bridge unavailable")
            self.log("Add androidx.webkit to gradle deps for proxy")
        self.refresh_auto_ui()
        self.refresh_vpn_ui()
        return root

    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self.log_lines.append(line)
        if len(self.log_lines) > 200:
            self.log_lines = self.log_lines[-200:]
        print(line)
        def _upd(dt):
            if self.auto_screen and self.auto_screen.log_label:
                self.auto_screen.log_label.text = "\n".join(self.log_lines[-30:])
        Clock.schedule_once(_upd, 0)

    def settings_path(self):
        return os.path.join(self.data_dir, "settings.json")

    def proxies_path(self):
        return os.path.join(self.data_dir, "proxies.json")

    def accounts_path(self):
        return os.path.join(self.data_dir, "accounts.json")

    def load_settings(self):
        data = read_json(self.settings_path(), {})
        self.recovery_emails = [e.strip() for e in data.get("recoveryEmails", []) if e.strip()]

    def save_settings(self):
        write_json_atomic(self.settings_path(), {"recoveryEmails": self.recovery_emails})

    def load_proxies(self):
        raw = read_json(self.proxies_path(), [])
        if not isinstance(raw, list):
            raw = []
        self.pool = []
        for line in raw:
            p = parse_proxy_line(line)
            if p:
                self.pool.append(p)
        self.pool_index = 0
        self.selected_proxy = 0
        if self.pool:
            set_upstream(self.pool[0])

    def save_proxies(self):
        lines = []
        for p in self.pool:
            if p.get("user"):
                lines.append(f"{p['scheme']}://{p['user']}:{p['pass']}@{p['host']}:{p['port']}")
            else:
                lines.append(f"{p['scheme']}://{p['host']}:{p['port']}")
        write_json_atomic(self.proxies_path(), lines)

    def next_proxy(self):
        with self.proxy_lock:
            if not self.pool:
                return None
            p = self.pool[self.pool_index % len(self.pool)]
            self.pool_index = (self.pool_index + 1) % len(self.pool)
            return p

    def next_recovery_email(self):
        if not self.recovery_emails:
            return ""
        e = self.recovery_emails[self.recovery_index % len(self.recovery_emails)]
        self.recovery_index = (self.recovery_index + 1) % len(self.recovery_emails)
        return e

    def save_account_record(self, rec):
        with DATA_LOCK:
            data = read_json(self.accounts_path(), [])
            if not isinstance(data, list):
                data = []
            data.append(rec)
            write_json_atomic(self.accounts_path(), data)

    def go(self, name):
        self.sm.current = name
        self.nav.set_active(name)
        if name == "auto":
            self.refresh_auto_ui()
        elif name == "vpn":
            self.refresh_vpn_ui()

    def open_menu(self):
        if self.phase == "idle":
            self.menu.open()

    def open_url(self, text):
        q = (text or "").strip()
        if not q:
            return
        if q.startswith("http://") or q.startswith("https://"):
            self.open_browse(q)
        elif "." in q and " " not in q:
            self.open_browse("https://" + q)
        else:
            self.open_browse("https://www.google.com/search?q=" + urllib.parse.quote(q))

    def open_browse(self, url):
        if self.running:
            self.log("auto running — stop first")
            return
        self.phase = "browse"
        self.webview_ctl.create()
        self.webview_ctl.load_url(url)
        self.topbar.set_active("Browsing", "CLOSE", self.close_webview)
        self.nav.opacity = 0
        self.nav.set_enabled(False)

    def close_webview(self, *a):
        if self.running:
            return
        self.phase = "idle"
        self.webview_ctl.destroy()
        self.topbar.set_inactive()
        self.nav.opacity = 1
        self.nav.set_enabled(True)

    def start_auto(self):
        if self.running:
            self.log("already running")
            return
        if self.phase == "browse":
            self.close_webview()
        if not self.pool:
            self.log("no proxy configured — add proxies in VPN tab")
            return
        if not self.recovery_emails:
            self.log("WARNING: no recovery emails — phone wall risk higher")
        if ANDROID and self.proxy_mode not in ("androidx",):
            self.log("BLOCKED: WebView proxy bridge unavailable")
            self.log("Add androidx.webkit:webkit:1.5.0 to gradle deps")
            return
        self.running = True
        self.phase = "signup"
        self.last_step = None
        self.webview_ctl.create()
        self.topbar.set_active("Starting auto...", "STOP", self.stop_auto)
        self.nav.opacity = 0
        self.nav.set_enabled(False)
        self.start_account()

    def stop_auto(self, *a):
        if not self.running and self.phase == "idle":
            return
        self.running = False
        self.phase = "idle"
        self.session_id += 1
        if self.poll_event:
            self.poll_event.cancel()
            self.poll_event = None
        self.poll_inflight = False
        self._poll_inflight_ts = 0.0
        self._code_dialog_open = False
        self.dismiss_code_dialog()
        self.webview_ctl.destroy()
        self.topbar.set_inactive()
        self.nav.opacity = 1
        self.nav.set_enabled(True)
        self.log("stopped")
        self.refresh_auto_ui()

    def start_account(self):
        if not self.running:
            return
        self.session_id += 1
        sid = self.session_id
        self.poll_inflight = False
        self._poll_inflight_ts = 0.0
        self.last_step = None
        self._code_prompted_sid = None
        self._code_prompt_time = 0.0
        self._code_dialog_open = False
        if self.poll_event:
            self.poll_event.cancel()
            self.poll_event = None
        self.topbar.set_active("Checking proxy...", "STOP", self.stop_auto)
        threading.Thread(target=self._prepare_account, args=(sid,), daemon=True).start()

    def _prepare_account(self, sid):
        entry = self.next_proxy()
        if not entry:
            Clock.schedule_once(lambda dt: self.fail_account(sid, "no_proxy"), 0)
            return
        set_upstream(entry)
        try:
            tele = fetch_telemetry(self.forwarder.port, timeout=18)
        except Exception as e:
            Clock.schedule_once(lambda dt: self.fail_account(sid, f"proxy_dead:{e}"), 0)
            return
        profile = {
            "lat": tele.get("lat", 0.0),
            "lng": tele.get("lng", 0.0),
            "tz": tele.get("timezone", "UTC"),
        }
        Clock.schedule_once(lambda dt: self._begin_account(sid, entry, profile, tele), 0)

    def _begin_account(self, sid, entry, profile, tele):
        if not self.running or sid != self.session_id:
            return
        rec_email = self.next_recovery_email()
        account = gen_account(rec_email)
        self.current_account = account
        self.account_profile = profile
        self.telemetry = tele
        self.vpn_connected = True
        self.log(f"account {account['username']} | proxy {entry['host']}:{entry['port']} | {tele.get('country','')}")
        self.topbar.set_active(f"Creating: {account['username']}", "STOP", self.stop_auto)
        try:
            self.webview_ctl.clear_session()
            self.webview_ctl.load_url(SIGNUP_URL)
        except Exception as e:
            self.log(f"webview load failed: {e}")
            self.fail_account(sid, "webview_failed")
            return
        self.poll_event = Clock.schedule_interval(lambda dt: self.poll_tick(sid), 0.6)
        Clock.schedule_once(lambda dt: self.poll_tick(sid), 0.3)
        self.refresh_auto_ui()
        self.refresh_vpn_ui()

    def build_bundle(self):
        acct = self.current_account or {}
        prof = self.account_profile or {}
        data_js = "window.__apex_signup_data=" + json.dumps(acct, ensure_ascii=True).replace("</", "<\\/") + ";"
        prof_js = "window.__ACTIVE_PROFILE__=" + json.dumps(prof, ensure_ascii=True) + ";"
        wrapped = (
            "(function(){try{"
            + prof_js + data_js +
            STEALTH_JS +
            AUTOMATION_JS +
            "}catch(e){window.__apex_fatal=String(e);}})();"
        )
        return wrapped

    def poll_tick(self, sid):
        if not self.running or sid != self.session_id:
            return False
        if self.poll_inflight:
            if time.time() - self._poll_inflight_ts > 12:
                self.log("poll watchdog reset")
                self.poll_inflight = False
            else:
                return True
        if self.webview_ctl.webview is None:
            return True
        self.poll_inflight = True
        self._poll_inflight_ts = time.time()
        self.webview_ctl.eval_js(POLL_CHECK_JS, lambda v: self.on_poll_value(sid, v))
        return True

    def on_poll_value(self, sid, val):
        Clock.schedule_once(lambda dt: self._process_poll(sid, val), 0)

    def _process_poll(self, sid, val):
        self.poll_inflight = False
        if not self.running or sid != self.session_id:
            return
        parsed = parse_state_value(val)
        if not parsed:
            return
        inj = bool(parsed.get("inj", True))
        if not inj:
            self.webview_ctl.eval_js(self.build_bundle())
            return
        state = parsed.get("st")
        if not isinstance(state, dict):
            return
        step = state.get("step", "none")
        if step != self.last_step:
            self.last_step = step
            self.log(f"step: {step}")
            self.topbar.set_active(f"Step: {step}", "STOP", self.stop_auto)
        err = state.get("error")
        if err:
            self.log(f"error: {err}")
            if err == "code_incorrect":
                self.webview_ctl.eval_js(
                    "if(window.__apex_state){window.__apex_state.error=null;}"
                )
                self._code_prompted_sid = None
                self._code_dialog_open = False
                Clock.schedule_once(lambda dt: self.prompt_email_code(), 0.8)
        if step == "done":
            self.finish_account(sid, state)
            return
        if step in ("phone_blocked", "error", "fatal", "exception"):
            self.fail_account(sid, step + ":" + str(state.get("error", "")))
            return
        if step == "email_code":
            now = time.time()
            if self._code_prompted_sid != sid or (
                not self._code_dialog_open and (now - self._code_prompt_time) > 25
            ):
                self._code_prompted_sid = sid
                self._code_prompt_time = now
                self.prompt_email_code()
        if step == "phone":
            self.topbar.set_active("Phone wall — trying skip", "STOP", self.stop_auto)

    def finish_account(self, sid, state):
        if not self.running or sid != self.session_id:
            return
        if self.poll_event:
            self.poll_event.cancel()
            self.poll_event = None
        self.poll_inflight = False
        self._poll_inflight_ts = 0.0
        email = state.get("email") or (self.current_account or {}).get("email")
        username = email.split("@")[0] if email else (self.current_account or {}).get("username", "")
        rec = dict(self.current_account or {})
        rec["email"] = email
        rec["username"] = username
        rec["createdAt"] = datetime.utcnow().isoformat() + "Z"
        rec["proxyUsed"] = (self.telemetry or {}).get("ip", "")
        rec["exitCountry"] = (self.telemetry or {}).get("country", "")
        try:
            self.save_account_record(rec)
            self.accounts_created += 1
            self.log(f"SAVED: {email}")
        except Exception as e:
            self.log(f"save failed: {e}")
        self.topbar.set_active(f"Saved: {email}", "STOP", self.stop_auto)
        self.refresh_auto_ui()
        self.session_id += 1
        next_sid = self.session_id
        Clock.schedule_once(lambda dt: self.schedule_next(next_sid), 2.0)

    def fail_account(self, sid, reason):
        if sid != self.session_id:
            return
        self.log(f"account failed ({reason}) — rotating proxy")
        if self.poll_event:
            self.poll_event.cancel()
            self.poll_event = None
        self.poll_inflight = False
        self._poll_inflight_ts = 0.0
        self._code_dialog_open = False
        self.dismiss_code_dialog()
        self.webview_ctl.clear_session()
        self.session_id += 1
        next_sid = self.session_id
        Clock.schedule_once(lambda dt: self.schedule_next(next_sid), 2.5)

    def schedule_next(self, sid):
        if not self.running or sid != self.session_id:
            return
        self.start_account()

    def dismiss_code_dialog(self):
        try:
            if self._dialog:
                self._dialog.dismiss()
                self._dialog = None
        except Exception:
            pass

    def prompt_email_code(self):
        if not ANDROID:
            self.log("email code required — attach dialog unavailable")
            return
        try:
            self.dismiss_code_dialog()
            activity = get_activity()
            AlertDialog = autoclass("android.app.AlertDialog")
            Builder = autoclass("android.app.AlertDialog$Builder")
            EditText = autoclass("android.widget.EditText")
            et = EditText(activity)
            et.setHint("Enter code from recovery email")
            self._dialog_et = et
            builder = Builder(activity)
            builder.setTitle("Email verification")
            builder.setView(et)

            def on_ok():
                self._code_dialog_open = False
                code = ""
                try:
                    code = et.getText().toString().strip()
                except Exception:
                    pass
                if code and self.webview_ctl.webview is not None:
                    js = "window.__apex_email_code=" + json.dumps(code) + ";"
                    js += "if(window.__apex_state){window.__apex_state.error=null;}"
                    self.webview_ctl.eval_js(js)

            def on_cancel():
                self._code_dialog_open = False
                # _code_prompted_sid reset NAHI — 25s timer khud re-prompt karega

            ok_listener = DialogClickListener(on_ok)
            cancel_listener = DialogClickListener(on_cancel)
            self._dialog_listener = (ok_listener, cancel_listener)
            builder.setPositiveButton("Submit", ok_listener)
            builder.setNegativeButton("Cancel", cancel_listener)
            self._dialog = builder.create()
            self._code_dialog_open = True
            self._dialog.show()
        except Exception as e:
            self._code_dialog_open = False
            self.log(f"dialog failed: {e}")

    def refresh_telemetry_async(self):
        threading.Thread(target=self._telemetry_thread, daemon=True).start()

    def _telemetry_thread(self):
        try:
            tele = fetch_telemetry(self.forwarder.port, timeout=18)
            Clock.schedule_once(lambda dt: self._telemetry_done(tele), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: self.log(f"telemetry failed: {e}"), 0)

    def _telemetry_done(self, tele):
        self.telemetry = tele
        self.vpn_connected = True
        self.refresh_vpn_ui()
        self.update_telemetry_modal()

    def refresh_vpn_ui(self):
        vs = self.vpn_screen
        if not vs:
            return
        vs.ring.set_connected(self.vpn_connected)
        if self.vpn_connected and self.telemetry:
            t = self.telemetry
            vs.status_lbl.text = f"Connected • {t.get('latency', 0)} ms"
            vs.status_lbl.color = GREEN
            vs.ip_title.text = f"Real IP — {t.get('country','')} ({t.get('country_code','')})"
            vs.ip_main.text = t.get("ip", "")
            vs.ip_sub.text = f"{t.get('isp','')} — tap for telemetry"
        else:
            vs.status_lbl.text = "Disconnected"
            vs.status_lbl.color = MUTED
            vs.ip_title.text = "Real IP — tap for telemetry"
            vs.ip_main.text = "not connected"
            vs.ip_sub.text = ""
        vs.list_box.clear_widgets()
        for i, p in enumerate(self.pool):
            selected = (i == self.selected_proxy)
            card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(58),
                           padding=(dp(12), dp(8)), spacing=dp(8),
                           border=(0.72, 0.52, 1.0, 0.9) if selected else VIOLET_LINE)
            col = BoxLayout(orientation="vertical")
            col.add_widget(Label(text=f"{p['scheme'].upper()} • {p['host']}:{p['port']}",
                                 color=WHITE, font_size=sp(12), halign="left"))
            col.add_widget(Label(text="tap to select", color=MUTED, font_size=sp(10), halign="left"))
            card.add_widget(col)
            dot = Label(text="●" if selected else "○", color=PURPLE2 if selected else MUTED,
                        font_size=sp(18), size_hint=(None, 1), width=dp(28))
            card.add_widget(dot)
            card.bind(on_touch_down=lambda inst, touch, idx=i: self._proxy_card_touch(inst, touch, idx))
            vs.list_box.add_widget(card)

    def _proxy_card_touch(self, inst, touch, idx):
        if inst.collide_point(*touch.pos):
            self.select_proxy(idx)
            return True
        return False

    def select_proxy(self, idx):
        if idx < 0 or idx >= len(self.pool):
            return
        self.selected_proxy = idx
        set_upstream(self.pool[idx])
        self.log(f"selected proxy {self.pool[idx]['host']}:{self.pool[idx]['port']}")
        if self.vpn_connected:
            self.vpn_connected = False
            self.telemetry = None
            self.refresh_vpn_ui()
            self.refresh_telemetry_async()
        else:
            self.refresh_vpn_ui()

    def toggle_vpn(self):
        if self.running:
            self.log("auto running — stop first")
            return
        if not self.vpn_connected:
            if not self.pool:
                self.log("no proxy profiles")
                return
            set_upstream(self.pool[self.selected_proxy])
            self.log("connecting tunnel...")
            self.refresh_telemetry_async()
        else:
            self.vpn_connected = False
            self.telemetry = None
            set_upstream(None)
            self.log("tunnel disconnected")
            self.refresh_vpn_ui()

    def show_telemetry_modal(self):
        if not self.telemetry:
            self.log("no telemetry yet — refresh first")
            return
        t = self.telemetry
        modal = ModalView(size_hint=(1, 1), background_color=(0, 0, 0, 0), auto_dismiss=True)
        wrap = FloatLayout()
        with wrap.canvas.before:
            Color(0, 0, 0, 0.6)
            self._tele_bg = Rectangle(pos=(0, 0), size=Window.size)
        wrap.bind(size=lambda inst, *a: setattr(self._tele_bg, "size", Window.size))
        card = CardBox(orientation="vertical", size_hint=(0.9, 0.75),
                       pos_hint={"center_x": 0.5, "center_y": 0.5},
                       padding=(dp(16), dp(14)), spacing=dp(8))
        card.add_widget(Label(text="Real Exit IP Telemetry", color=WHITE, font_size=sp(16), bold=True,
                              size_hint=(1, None), height=dp(30), halign="left"))
        self._tele_labels = {}
        rows = [
            ("country", f"{t.get('country','')} ({t.get('country_code','')})"),
            ("ip", t.get("ip", "")),
            ("city", f"{t.get('city','')} / {t.get('region','')}"),
            ("isp", t.get("isp", "")),
            ("asn", f"AS{t.get('asn','')}"),
            ("tz", t.get("timezone", "")),
            ("path", "Encrypted tunnel via local forwarder"),
            ("lat", f"{t.get('latency',0)} ms"),
            ("engine", "HTTPS tunnel via ipwho.is"),
        ]
        for k, v in rows:
            row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(26))
            row.add_widget(Label(text=k, color=MUTED, font_size=sp(11), halign="left"))
            val = Label(text=v, color=WHITE, font_size=sp(11), halign="right")
            val.bind(size=lambda *a, x=val: setattr(x, "text_size", (x.width, None)))
            row.add_widget(val)
            self._tele_labels[k] = val
            card.add_widget(row)
        btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46), spacing=dp(8))
        close_btn = PillButton(text="Close", font_size=sp(12),
                               bg=(0.10, 0.09, 0.16, 0.95))
        close_btn.bind(on_press=lambda *a: modal.dismiss())
        refresh_btn = PillButton(text="Refresh IP", font_size=sp(12))
        refresh_btn.bind(on_press=lambda *a: self.refresh_telemetry_async())
        btns.add_widget(close_btn)
        btns.add_widget(refresh_btn)
        card.add_widget(btns)
        wrap.add_widget(card)
        modal.add_widget(wrap)
        modal.open()

    def update_telemetry_modal(self):
        t = self.telemetry
        if not t or not self._tele_labels:
            return
        m = self._tele_labels
        try:
            m["country"].text = f"{t.get('country','')} ({t.get('country_code','')})"
            m["ip"].text = t.get("ip", "")
            m["city"].text = f"{t.get('city','')} / {t.get('region','')}"
            m["isp"].text = t.get("isp", "")
            m["asn"].text = f"AS{t.get('asn','')}"
            m["tz"].text = t.get("timezone", "")
            m["lat"].text = f"{t.get('latency',0)} ms"
        except Exception:
            pass

    def refresh_auto_ui(self):
        a = self.auto_screen
        if not a:
            return
        a.status_lbl.text = f"Status: {'running' if self.running else 'idle'}"
        a.proxy_lbl.text = f"Proxies: {len(self.pool)}"
        a.acc_lbl.text = f"Accounts created: {self.accounts_created}"
        a.rot_lbl.text = "Rotation: ON (per attempt)"

    def _make_modal(self, title, height=0.72):
        modal = ModalView(size_hint=(1, 1), background_color=(0, 0, 0, 0), auto_dismiss=True)
        wrap = FloatLayout()
        with wrap.canvas.before:
            Color(0, 0, 0, 0.6)
            self._m_bg = Rectangle(pos=(0, 0), size=Window.size)
        wrap.bind(size=lambda inst, *a: setattr(self._m_bg, "size", Window.size))
        card = CardBox(orientation="vertical", size_hint=(0.92, height),
                       pos_hint={"center_x": 0.5, "center_y": 0.5},
                       padding=(dp(14), dp(12)), spacing=dp(8))
        card.add_widget(Label(text=title, color=WHITE, font_size=sp(16), bold=True,
                              size_hint=(1, None), height=dp(30), halign="left"))
        wrap.add_widget(card)
        modal.add_widget(wrap)
        return modal, card, wrap

    def open_recovery_modal(self):
        modal, card, wrap = self._make_modal("Recovery Emails", height=0.66)
        ta = TextInput(text="\n".join(self.recovery_emails), multiline=True,
                       background_color=(0.05, 0.045, 0.09, 1), foreground_color=WHITE,
                       cursor_color=PURPLE2, font_size=sp(13),
                       hint_text="one email per line (non-Gmail recommended)")
        card.add_widget(ta)
        def save(*a):
            vals = [x.strip() for x in ta.text.splitlines() if x.strip()]
            self.recovery_emails = vals
            self.save_settings()
            self.log(f"recovery emails: {len(vals)}")
            modal.dismiss()
        btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46), spacing=dp(8))
        c = PillButton(text="Cancel", font_size=sp(12), bg=(0.10, 0.09, 0.16, 0.95))
        c.bind(on_press=lambda *a: modal.dismiss())
        s = PillButton(text="Save", font_size=sp(12))
        s.bind(on_press=save)
        btns.add_widget(c)
        btns.add_widget(s)
        card.add_widget(btns)
        modal.open()

    def open_add_proxy_modal(self):
        modal, card, wrap = self._make_modal("Add Proxy Profiles", height=0.68)
        card.add_widget(Label(text="http://user:pass@host:port\nsocks5://user:pass@host:port",
                              color=MUTED, font_size=sp(10), size_hint=(1, None), height=dp(30), halign="left"))
        ta = TextInput(multiline=True, background_color=(0.05, 0.045, 0.09, 1),
                       foreground_color=WHITE, cursor_color=PURPLE2, font_size=sp(12))
        card.add_widget(ta)
        def save(*a):
            added = 0
            for line in ta.text.splitlines():
                p = parse_proxy_line(line)
                if p:
                    self.pool.append(p)
                    added += 1
            if added:
                self.save_proxies()
                if len(self.pool) == added:
                    set_upstream(self.pool[0])
                self.log(f"added {added} proxies, total {len(self.pool)}")
            self.refresh_vpn_ui()
            self.refresh_auto_ui()
            modal.dismiss()
        btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46), spacing=dp(8))
        c = PillButton(text="Cancel", font_size=sp(12), bg=(0.10, 0.09, 0.16, 0.95))
        c.bind(on_press=lambda *a: modal.dismiss())
        s = PillButton(text="Save", font_size=sp(12))
        s.bind(on_press=save)
        btns.add_widget(c)
        btns.add_widget(s)
        card.add_widget(btns)
        modal.open()

    def open_accounts_modal(self):
        modal, card, wrap = self._make_modal("Accounts Log", height=0.76)
        scroll = ScrollView(size_hint=(1, 1))
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        box.bind(minimum_height=box.setter("height"))
        data = read_json(self.accounts_path(), [])
        if not data:
            box.add_widget(Label(text="no accounts yet", color=MUTED, font_size=sp(12),
                                 size_hint=(1, None), height=dp(30)))
        for rec in reversed(data[-80:]):
            row = CardBox(orientation="vertical", size_hint=(1, None), height=dp(74),
                          padding=(dp(10), dp(6)), spacing=dp(2))
            row.add_widget(Label(text=rec.get("email", ""), color=WHITE, font_size=sp(12), halign="left"))
            row.add_widget(Label(text=f"pass: {rec.get('password','')}", color=MUTED, font_size=sp(10), halign="left"))
            row.add_widget(Label(text=f"rec: {rec.get('recoveryEmail','')} | {rec.get('exitCountry','')}",
                                 color=MUTED, font_size=sp(10), halign="left"))
            box.add_widget(row)
        scroll.add_widget(box)
        card.add_widget(scroll)
        close = PillButton(text="Close", size_hint=(1, None), height=dp(44), font_size=sp(12),
                           bg=(0.10, 0.09, 0.16, 0.95))
        close.bind(on_press=lambda *a: modal.dismiss())
        card.add_widget(close)
        modal.open()

    def on_pause(self):
        return True

    def on_stop(self):
        self.running = False
        self.session_id += 1
        if self.poll_event:
            try:
                self.poll_event.cancel()
            except Exception:
                pass
            self.poll_event = None
        self.dismiss_code_dialog()
        try:
            self.webview_ctl.destroy()
        except Exception:
            pass
        try:
            clear_webview_proxy()
        except Exception:
            pass
        if self.forwarder:
            try:
                self.forwarder.stop()
            except Exception:
                pass


if __name__ == "__main__":
    ApexApp().run()
