# ═══════════════════════════════════════════════════════════════════════
# Apex Browser v4.3.1 — Stealth Browser + Proxy VPN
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
from datetime import datetime
from collections import deque

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.properties import NumericProperty
from kivy.resources import resource_find
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse
from kivy.graphics.texture import Texture
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.modalview import ModalView
from kivy.uix.image import Image
from kivy.metrics import dp, sp
from kivy.animation import Animation

try:
    from jnius import PythonJavaClass, java_method, autoclass
    ANDROID = True
except Exception:
    ANDROID = False

BG = (0.035, 0.025, 0.070, 1)
PANEL = (0.055, 0.045, 0.105, 0.96)
PURPLE = (0.58, 0.30, 0.98, 1)
PURPLE2 = (0.78, 0.55, 1.0, 1)
VIOLET_LINE = (0.48, 0.30, 0.86, 0.65)
CYAN = (0.25, 0.88, 1.0, 1)
GREEN = (0.20, 0.90, 0.66, 1)
ORANGE = (1.0, 0.52, 0.15, 1)
DANGER = (0.95, 0.25, 0.32, 1)
WHITE = (0.97, 0.96, 1.0, 1)
MUTED = (0.62, 0.58, 0.78, 1)
DARKTXT = (0.20, 0.18, 0.32, 1)

APP_NAME = "Apex Browser"
APP_VERSION = "4.3.1"
SIGNUP_URL = "https://accounts.google.com/signup/v2/createaccount?flowName=GlifWebSignupFlow&flowEntry=SignUp"

FIRST_NAMES = ["James","John","Robert","Michael","William","David","Richard","Joseph","Thomas","Charles","Daniel","Matthew","Anthony","Mark","Donald","Steven","Paul","Andrew","Joshua","Kenneth","Mary","Patricia","Jennifer","Linda","Elizabeth","Barbara","Susan","Jessica","Sarah","Karen","Nancy","Lisa","Betty","Margaret","Sandra","Ashley","Dorothy","Kimberly","Emily","Donna"]
LAST_NAMES = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson","White","Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker","Young","Allen","King"]
GENDERS = ["female", "male"]

DATA_LOCK = threading.Lock()
_PROXY_RUNNABLE = None
_CLEAR_RUNNABLE = None
_PROXY_ERROR = ""
_UI_RUNNABLES = deque(maxlen=128)

STEALTH_JS = r"""
(function(){
  try {
    if (window.__apex_stealth_applied) return;
    window.__apex_stealth_applied = true;
    function P(){ return window.__ACTIVE_PROFILE__ || {}; }
    function mask(obj, props){
      if (!obj) return;
      for (var k in props){
        try {
          Object.defineProperty(obj, k, {
            get: (function(v){ return function(){ return v; }; })(props[k]),
            set: function(){},
            configurable: true,
            enumerable: true
          });
        } catch(e){}
      }
    }
    var _p = P();
    try {
      mask(navigator, {
        userAgent: _p.ua || "Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        platform: _p.platform || "Linux armv8l",
        vendor: _p.vendor || "Google Inc.",
        hardwareConcurrency: _p.cores || 8,
        deviceMemory: _p.memory || 8,
        maxTouchPoints: _p.maxTouchPoints || 5,
        language: (_p.languages && _p.languages[0]) || "en-US",
        languages: _p.languages || ["en-US","en"],
        webdriver: false,
        onLine: true,
        doNotTrack: "1"
      });
    } catch(e){}
    try {
      var uad = {
        brands: [
          {brand:"Not_A Brand",version:"8"},
          {brand:"Chromium",version:"120"},
          {brand:"Google Chrome",version:"120"}
        ],
        mobile: true,
        platform: "Android",
        getHighEntropyValues: function(){
          return Promise.resolve({
            model:"Pixel 7 Pro",
            platform:"Android",
            platformVersion:"13.0.0",
            architecture:"arm64",
            bitness:"64",
            fullVersion:"120.0.0.0",
            mobile:true
          });
        }
      };
      Object.defineProperty(navigator, "userAgentData", {
        get: function(){ return uad; },
        configurable: true,
        enumerable: true
      });
    } catch(e){}
    try {
      var w = _p.width || 412;
      var h = _p.height || 892;
      var d = _p.dpr || 3.5;
      mask(window, { devicePixelRatio: d });
      mask(window.screen, {
        width: w, height: h, availWidth: w, availHeight: h - 48
      });
      mask(window, {
        innerWidth: w, innerHeight: h,
        outerWidth: w, outerHeight: h + 48,
        screenX: 0, screenY: 0, screenLeft: 0, screenTop: 0
      });
    } catch(e){}
    try {
      var proto = Object.getPrototypeOf(navigator);
      var arr = new Proxy([], {
        get: function(t,k){
          if (k === "item") return function(i){ return t[i]; };
          if (k === "refresh") return function(){};
          return t[k];
        }
      });
      Object.defineProperty(proto, "plugins", { get: function(){ return arr; }, configurable: true });
      Object.defineProperty(proto, "mimeTypes", { get: function(){ return arr; }, configurable: true });
    } catch(e){}
    try {
      Date.prototype.getTimezoneOffset = function(){
        var p = P();
        var lng = (typeof p.lng === "number") ? p.lng : 0.0;
        return Math.round(lng / 15) * -60;
      };
      var origRes = Intl.DateTimeFormat.prototype.resolvedOptions;
      if (origRes && !origRes.__apex){
        Intl.DateTimeFormat.prototype.resolvedOptions = function(){
          var o = origRes.call(this);
          var p = P();
          o.timeZone = p.tz || "UTC";
          return o;
        };
        Intl.DateTimeFormat.prototype.resolvedOptions.__apex = true;
      }
    } catch(e){}
    try {
      if (navigator.geolocation){
        navigator.geolocation.getCurrentPosition = function(ok){
          if (typeof ok === "function"){
            setTimeout(function(){
              var p = P();
              ok({
                coords: {
                  accuracy: 80,
                  latitude: (typeof p.lat === "number") ? p.lat : 0.0,
                  longitude: (typeof p.lng === "number") ? p.lng : 0.0
                },
                timestamp: Date.now()
              });
            }, 120);
          }
        };
        navigator.geolocation.watchPosition = function(ok){
          if (typeof ok === "function"){
            setTimeout(function(){
              var p = P();
              ok({
                coords: {
                  accuracy: 80,
                  latitude: (typeof p.lat === "number") ? p.lat : 0.0,
                  longitude: (typeof p.lng === "number") ? p.lng : 0.0
                },
                timestamp: Date.now()
              });
            }, 100);
          }
          return 1;
        };
      }
    } catch(e){}
    try {
      var patchGL = function(Proto){
        if (!Proto || !Proto.prototype || Proto.prototype.getParameter.__apex) return;
        var orig = Proto.prototype.getParameter;
        var wrapped = function(p){
          var pf = P();
          if (p === 37445) return pf.vendor || "Google Inc.";
          if (p === 37446) return pf.renderer || "Adreno (TM) 740";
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
          var step = Math.max(4, Math.floor(d.data.length / 1200) * 4);
          for (var i = 0; i < d.data.length; i += step){
            d.data[i] = Math.max(0, Math.min(255, d.data[i] + ((i % 3) - 1)));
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
          if (window.RTCSessionDescription){
            return new RTCSessionDescription({ type: desc.type, sdp: sdp });
          }
          return { type: desc.type, sdp: sdp };
        };
        var oO = window.RTCPeerConnection.prototype.createOffer;
        window.RTCPeerConnection.prototype.createOffer = function(){
          return oO.apply(this, arguments).then(clean);
        };
        var oA = window.RTCPeerConnection.prototype.createAnswer;
        window.RTCPeerConnection.prototype.createAnswer = function(){
          return oA.apply(this, arguments).then(clean);
        };
      }
    } catch(e){}
    try {
      Object.defineProperty(navigator, "connection", {
        get: function(){
          return { effectiveType:"4g", roundTripTime: 50, downlink: 10, saveData: false };
        },
        configurable: true
      });
    } catch(e){}
    try {
      window.__webdriver_evaluate = false;
      window.__selenium_evaluate = false;
      window.__driver_evaluate = false;
      window.__webdriver_script_fn = false;
      window.__fxdriver_evaluate = false;
      window.__webdriver_script_func = false;
    } catch(e){}
    try {
      if (window.performance && !window.performance.now.__apex){
        var oN = window.performance.now.bind(window.performance);
        var wN = function(){ return oN() + ((Date.now() % 7) - 3); };
        wN.__apex = true;
        window.performance.now = wN;
      }
    } catch(e){}
    try {
      if (window.requestAnimationFrame && !window.requestAnimationFrame.__apex){
        var oR = window.requestAnimationFrame;
        var wR = function(cb){
          return oR(function(t){ cb(t + ((Date.now() % 5) - 2)); });
        };
        wR.__apex = true;
        window.requestAnimationFrame = wR;
      }
    } catch(e){}
    try {
      if (window.chrome && window.chrome.runtime){
        window.chrome.runtime = undefined;
      }
    } catch(e){}
  } catch(e){}
})();
"""

AUTO_SKIP_JS = r"""
(function(){
  try {
    if (window.__apex_autoskip_applied) return;
    window.__apex_autoskip_applied = true;
    function vis(el){
      if (!el) return false;
      try {
        var r = el.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) return false;
        var st = window.getComputedStyle(el);
        if (st.display === "none" || st.visibility === "hidden") return false;
        if (parseFloat(st.opacity) === 0) return false;
        return true;
      } catch(e){ return false; }
    }
    function clickByText(phrases){
      var els = document.querySelectorAll('button, a, span, div[role="button"], [jsname]');
      for (var i = 0; i < els.length; i++){
        var el = els[i];
        if (!vis(el)) continue;
        var t = ((el.textContent || "") + "").replace(/\s+/g, " ").trim().toLowerCase();
        if (!t || t.length > 90) continue;
        for (var j = 0; j < phrases.length; j++){
          var ph = phrases[j];
          var hit = false;
          if (ph === "skip"){ hit = (t === "skip"); }
          else { hit = (t.indexOf(ph) !== -1); }
          if (hit){
            var target = el;
            try { target = el.closest('button, a, [role="button"]') || el; } catch(e){}
            if (vis(target)){
              try { target.click(); return true; } catch(e){}
            }
          }
        }
      }
      return false;
    }
    var PHRASES = [
      "use my current email address",
      "use your current email address",
      "use existing email",
      "use my current email",
      "try another way",
      "i don't have a phone",
      "skip"
    ];
    var ticks = 0;
    var iv = setInterval(function(){
      try {
        ticks++;
        if (ticks > 60) { clearInterval(iv); return; }
        var host = (location.hostname || "").toLowerCase();
        if (host.indexOf("accounts.google.com") === -1) return;
        var bt = (document.body && document.body.innerText || "").toLowerCase();
        var onPhone = (bt.indexOf("phone number") !== -1 ||
                       bt.indexOf("verify your phone") !== -1 ||
                       bt.indexOf("phone number verification") !== -1 ||
                       !!document.querySelector('#phoneNumberId, input[name="phoneNumber"], input[type="tel"]'));
        if (!onPhone) return;
        clickByText(PHRASES);
      } catch(e){}
    }, 1200);
    window.__apex_autoskip_stop = function(){ clearInterval(iv); };
  } catch(e){}
})();
"""

def gen_password(n=14):
    chars = string.ascii_letters + string.digits + "!@#$%&*"
    return "".join(secrets.choice(chars) for _ in range(n))

def gen_identity():
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    base = f"{first.lower()}.{last.lower()}"
    username = f"{base}{random.randint(1000, 9999)}"
    return {
        "firstName": first,
        "lastName": last,
        "username": username,
        "email": f"{username}@gmail.com",
        "password": gen_password(),
        "birthDay": random.randint(1, 27),
        "birthMonth": random.randint(1, 12),
        "birthYear": random.randint(1985, 2001),
        "gender": random.choice(GENDERS),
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

def circle_points(cx, cy, r, n=64, start=0.0, end=360.0):
    pts = []
    steps = max(8, int(n))
    for k in range(steps + 1):
        a = math.radians(start + (end - start) * k / steps)
        pts += [cx + r * math.cos(a), cy + r * math.sin(a)]
    return pts

def left_label(text, **kw):
    lbl = Label(text=text, halign="left", valign="middle", **kw)
    lbl.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
    return lbl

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

def open_tunnel(up, target_host, target_port, timeout=35):
    if target_host.startswith("[") and target_host.endswith("]"):
        target_host = target_host[1:-1]
    if not up or not up.get("host"):
        return socket.create_connection((target_host, target_port), timeout=timeout)
    sock = socket.create_connection((up["host"], up["port"]), timeout=timeout)
    sock.settimeout(timeout)
    if up.get("scheme") == "socks5":
        _socks5_connect(sock, up.get("user", ""), up.get("pass", ""), target_host, target_port)
        return sock
    req = f"CONNECT {target_host}:{target_port} HTTP/1.1\r\nHost: {target_host}:{target_port}\r\n"
    if up.get("user"):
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
            up = self.server.forwarder.snapshot_upstream()
            if method == "CONNECT":
                self._do_connect(up, target)
            else:
                self._do_http(up, method, target, headers)
        except Exception:
            pass

    def _do_connect(self, up, target):
        if ":" not in target:
            return
        th, tp = target.rsplit(":", 1)
        try:
            tp = int(tp)
        except Exception:
            return
        try:
            sock = open_tunnel(up, th, tp, self.timeout)
        except Exception:
            self._send(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            return
        try:
            self._send(b"HTTP/1.1 200 Connection Established\r\n\r\n")
            sock.settimeout(300.0)
            try:
                self.connection.settimeout(300.0)
            except Exception:
                pass
            self._relay(sock)
        finally:
            try:
                sock.close()
            except Exception:
                pass

    def _do_http(self, up, method, target, headers):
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
        if host.startswith("[") and host.endswith("]"):
            host = host[1:-1]
        try:
            if not up.get("host"):
                sock = socket.create_connection((host, port), timeout=self.timeout)
                origin_form = True
            elif up.get("scheme") == "socks5":
                sock = socket.create_connection((up["host"], up["port"]), timeout=self.timeout)
                _socks5_connect(sock, up.get("user", ""), up.get("pass", ""), host, port)
                origin_form = True
            else:
                sock = socket.create_connection((up["host"], up["port"]), timeout=self.timeout)
                origin_form = False
            sock.settimeout(120.0)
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
            if not origin_form and up.get("user"):
                auth = base64.b64encode(f"{up['user']}:{up['pass']}".encode()).decode()
                req += f"Proxy-Authorization: Basic {auth}\r\n"
            req += "Connection: close\r\n\r\n"
            content_len = 0
            try:
                content_len = int(headers.get("content-length", "0") or 0)
            except Exception:
                content_len = 0
            body = b""
            if content_len > 0:
                try:
                    body = self.rfile.read(min(content_len, 2 * 1024 * 1024))
                except Exception:
                    body = b""
            sock.sendall(req.encode() + body)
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
        self._lock = threading.Lock()
        self._up = {"scheme": "http", "host": "", "port": 0, "user": "", "pass": ""}

    def set_upstream(self, entry):
        with self._lock:
            if not entry:
                self._up = {"scheme": "http", "host": "", "port": 0, "user": "", "pass": ""}
            else:
                self._up = {
                    "scheme": entry.get("scheme", "socks5"),
                    "host": entry.get("host", ""),
                    "port": int(entry.get("port", 0) or 0),
                    "user": entry.get("user", ""),
                    "pass": entry.get("pass", ""),
                }

    def snapshot_upstream(self):
        with self._lock:
            return dict(self._up)

    def start(self):
        self.port = find_free_port()
        self.server = _ThreadedProxyServer(("127.0.0.1", self.port), _ProxyHandler)
        self.server.forwarder = self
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

def test_proxy_entry(entry, timeout=16):
    fwd = Forwarder()
    try:
        port = fwd.start()
        fwd.set_upstream(entry)
        return fetch_telemetry(port, timeout=timeout)
    finally:
        fwd.stop()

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

def run_on_ui(fn, wait=True, timeout=5.0):
    if not ANDROID:
        return fn()
    activity = get_activity()
    if activity is None:
        return fn()
    result = {}

    def _target():
        try:
            result["value"] = fn()
        except Exception as e:
            result["error"] = e

    runnable = JavaRunnable(_target)
    _UI_RUNNABLES.append(runnable)
    try:
        activity.runOnUiThread(runnable)
    except Exception:
        if wait:
            raise
        return None
    if not wait:
        return None
    t0 = time.time()
    while time.time() - t0 < timeout:
        if "value" in result or "error" in result:
            break
        time.sleep(0.01)
    if "error" in result:
        raise result["error"]
    return result.get("value")

class WebViewCtl:
    def __init__(self):
        self.webview = None
        self.cbs = deque(maxlen=64)
        self.document_start_supported = False

    def create(self, top_px=None, bottom_px=None):
        if not ANDROID or self.webview is not None:
            return self.webview
        if top_px is None:
            top_px = dp(52)
        if bottom_px is None:
            bottom_px = dp(80)

        def _do():
            if self.webview is not None:
                return self.webview
            activity = get_activity()
            WebView = autoclass("android.webkit.WebView")
            WebViewClient = autoclass("android.webkit.WebViewClient")
            FrameLayoutParams = autoclass("android.widget.FrameLayout$LayoutParams")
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

            try:
                WebViewCompat = autoclass("androidx.webkit.WebViewCompat")
                HashSet = autoclass("java.util.HashSet")
                origins = HashSet()
                origins.add("*")
                script = STEALTH_JS + "\n" + AUTO_SKIP_JS
                WebViewCompat.addDocumentStartJavaScript(wv, script, origins)
                self.document_start_supported = True
            except Exception:
                self.document_start_supported = False

            lp = FrameLayoutParams(-1, -1)
            lp.setMargins(0, int(top_px), 0, int(bottom_px))
            activity.addContentView(wv, lp)
            self.webview = wv
            return wv

        return run_on_ui(_do, wait=True, timeout=10.0)

    def set_visible(self, vis):
        wv = self.webview
        if not ANDROID or wv is None:
            return

        def _do():
            try:
                wv.setVisibility(0 if vis else 4)
            except Exception:
                pass

        run_on_ui(_do, wait=False)

    def pause(self):
        wv = self.webview
        if not ANDROID or wv is None:
            return
        run_on_ui(lambda: wv.onPause(), wait=False)

    def resume(self):
        wv = self.webview
        if not ANDROID or wv is None:
            return
        run_on_ui(lambda: wv.onResume(), wait=False)

    def clear_session(self):
        wv = self.webview
        if not ANDROID or wv is None:
            return

        def _do():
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
                wv.clearCache(True)
                wv.clearHistory()
                wv.clearFormData()
            except Exception:
                pass

        try:
            run_on_ui(_do, wait=True, timeout=6.0)
        except Exception:
            pass

    def load_url(self, url):
        wv = self.webview
        if wv is None:
            return

        def _do():
            try:
                wv.loadUrl(url)
            except Exception:
                pass

        run_on_ui(_do, wait=False)

    def eval_js(self, js, cb=None):
        wv = self.webview
        if not ANDROID or wv is None:
            if cb:
                cb("")
            return
        cb_obj = JsValueCallback(cb or (lambda v: None))
        self.cbs.append(cb_obj)

        def _do():
            try:
                wv.evaluateJavascript(js, cb_obj)
            except Exception:
                if cb:
                    cb("")

        run_on_ui(_do, wait=False)

    def get_url(self):
        wv = self.webview
        if not ANDROID or wv is None:
            return ""

        def _do():
            try:
                return wv.getUrl()
            except Exception:
                return ""

        try:
            return run_on_ui(_do, wait=True, timeout=3.0) or ""
        except Exception:
            return ""

    def can_go_back(self):
        wv = self.webview
        if not ANDROID or wv is None:
            return False

        def _do():
            try:
                return bool(wv.canGoBack())
            except Exception:
                return False

        try:
            return bool(run_on_ui(_do, wait=True, timeout=2.0))
        except Exception:
            return False

    def go_back(self):
        wv = self.webview
        if wv is not None:
            run_on_ui(lambda: wv.goBack(), wait=False)

    def go_forward(self):
        wv = self.webview
        if wv is not None:
            run_on_ui(lambda: wv.goForward(), wait=False)

    def reload(self):
        wv = self.webview
        if wv is not None:
            run_on_ui(lambda: wv.reload(), wait=False)

    def destroy(self):
        wv = self.webview
        self.webview = None
        self.cbs.clear()
        if not ANDROID or wv is None:
            return

        def _do():
            try:
                parent = wv.getParent()
                if parent is not None:
                    parent.removeView(wv)
            except Exception:
                pass
            try:
                wv.destroy()
            except Exception:
                pass

        try:
            run_on_ui(_do, wait=True, timeout=5.0)
        except Exception:
            pass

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
    global _PROXY_ERROR
    if not ANDROID:
        return "desktop"

    def _do():
        global _PROXY_RUNNABLE, _PROXY_ERROR
        _PROXY_ERROR = ""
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
            except Exception as e1:
                _PROXY_ERROR += f"setProxyOverride1:{e1};"
                executor = _get_proxy_executor(activity)
                if executor is None:
                    raise
                pc.setProxyOverride(cfg, executor, runnable)
            mode = "androidx"
        except Exception as e:
            _PROXY_ERROR = str(e)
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
        except Exception as e:
            _PROXY_ERROR += f" sys:{e}"
        return mode

    try:
        res = run_on_ui(_do, wait=True, timeout=8.0)
        return res or "none"
    except Exception as e:
        _PROXY_ERROR = str(e)
        return "none"

def clear_webview_proxy():
    global _CLEAR_RUNNABLE
    if not ANDROID:
        return

    def _do():
        global _CLEAR_RUNNABLE
        try:
            PC = autoclass("androidx.webkit.ProxyController")
            pc = PC.getInstance()
            runnable = JavaRunnable(lambda: None)
            _CLEAR_RUNNABLE = runnable
            try:
                pc.clearProxyOverride(runnable)
            except Exception:
                executor = _get_proxy_executor(get_activity())
                if executor is not None:
                    pc.clearProxyOverride(executor, runnable)
        except Exception:
            pass

    try:
        run_on_ui(_do, wait=True, timeout=5.0)
    except Exception:
        pass

def make_bg_texture(w=120, h=240):
    tex = Texture.create(size=(w, h), colorfmt="rgba")
    buf = bytearray(w * h * 4)
    for y in range(h):
        fy = y / (h - 1)
        for x in range(w):
            fx = x / (w - 1)
            r, g, b = 0.045, 0.030, 0.085
            dx = fx - 0.25
            dy = fy - 0.78
            d = dx * dx * 1.1 + dy * dy * 1.7
            glow = max(0.0, 1.0 - d * 2.4)
            r += 0.17 * glow
            g += 0.06 * glow
            b += 0.36 * glow
            for off, amp in ((0.34, 0.05), (0.48, 0.06), (0.64, 0.05)):
                yl = off - 0.12 * fx + amp * math.sin(fx * 7.0 + off * 9.0)
                if abs(fy - yl) < 0.0034:
                    r += 0.20
                    g += 0.10
                    b += 0.38
            v = 0.55 + 0.45 * min(1.0, fy * 1.4)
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
    press = NumericProperty(0.0)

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
        self.bind(pos=self._u, size=self._u, state=self._st, disabled=self._st, press=self._apply_press)
        self._apply_press()

    def _u(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size
        r = self.radius
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, r, r, r, r)

    def _st(self, *a):
        target = 1.0 if (self.disabled or self.state == "down") else 0.0
        try:
            Animation.cancel_all(self, "press")
        except Exception:
            pass
        Animation(press=target, d=0.08, t="out_quad").start(self)

    def _apply_press(self, *a):
        f = 1.0 - 0.45 * self.press
        self._c.rgba = (self.bg[0] * f, self.bg[1] * f, self.bg[2] * f, self.bg[3])

class BrandIcon(Button):
    press_scale = NumericProperty(1.0)

    def __init__(self, letter, bg, fg=WHITE, **kw):
        super().__init__(text=letter, **kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = fg
        self.font_size = sp(20)
        self.bold = True
        self._bg = bg
        with self.canvas.before:
            self._c = Color(*bg)
            self._el = Ellipse()
        self.bind(pos=self._u, size=self._u, state=self._st, press_scale=self._u)
        self._u()

    def _u(self, *a):
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) * 0.5 * self.press_scale
        self._el.pos = (cx - r, cy - r)
        self._el.size = (r * 2, r * 2)

    def _st(self, *a):
        if self.state == "down":
            self._c.rgba = (self._bg[0] * 0.75, self._bg[1] * 0.75, self._bg[2] * 0.75, self._bg[3])
            try:
                Animation.cancel_all(self, "press_scale")
            except Exception:
                pass
            Animation(press_scale=0.88, d=0.08, t="out_quad").start(self)
        else:
            self._c.rgba = self._bg
            try:
                Animation.cancel_all(self, "press_scale")
            except Exception:
                pass
            Animation(press_scale=1.0, d=0.12, t="out_quad").start(self)

class HamburgerButton(Button):
    def __init__(self, **kw):
        super().__init__(text="", **kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        with self.canvas.before:
            self._c = Color(*WHITE)
            self._l1 = Line(width=2.0)
            self._l2 = Line(width=2.0)
            self._l3 = Line(width=2.0)
        self.bind(pos=self._u, size=self._u)
        self._u()

    def _u(self, *a):
        if self.width <= 1:
            return
        cx, cy = self.center_x, self.center_y
        w = dp(11)
        gap = dp(5)
        self._l1.points = [cx - w, cy + gap, cx + w, cy + gap]
        self._l2.points = [cx - w, cy, cx + w, cy]
        self._l3.points = [cx - w, cy - gap, cx + w, cy - gap]

class SearchIcon(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas:
            self._c = Color(*DARKTXT)
            self._l1 = Line(width=1.8)
            self._l2 = Line(width=1.8)
        self.bind(pos=self._u, size=self._u)
        self._u()

    def _u(self, *a):
        if self.width <= 1:
            return
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) * 0.26
        self._l1.points = circle_points(cx - r * 0.2, cy + r * 0.2, r, 20)
        self._l2.points = [cx + r * 0.55, cy - r * 0.55, cx + r * 1.05, cy - r * 1.05]

class StatusDot(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas:
            self._c = Color(*MUTED)
            self._e = Ellipse()
        self.bind(pos=self._u, size=self._u)
        self._u()

    def _u(self, *a):
        if self.width <= 1:
            return
        r = min(self.width, self.height) * 0.28
        self._e.pos = (self.center_x - r, self.center_y - r)
        self._e.size = (r * 2, r * 2)

    def set_color(self, col):
        self._c.rgba = col

class Dot(Widget):
    def __init__(self, selected=False, **kw):
        super().__init__(**kw)
        self._sel = selected
        with self.canvas:
            self._c1 = Color(*(PURPLE2 if selected else MUTED))
            self._e1 = Ellipse()
            self._c2 = Color(*WHITE)
            self._e2 = Ellipse()
            self._c3 = Color(*MUTED)
            self._l = Line(width=1.5)
        self.bind(pos=self._u, size=self._u)
        self._u()

    def _u(self, *a):
        if self.width <= 1:
            return
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) * 0.38
        if self._sel:
            self._e1.pos = (cx - r, cy - r)
            self._e1.size = (r * 2, r * 2)
            self._e2.pos = (cx - r * 0.38, cy - r * 0.38)
            self._e2.size = (r * 0.76, r * 0.76)
        else:
            self._e1.size = (0, 0)
            self._e2.size = (0, 0)
        self._l.points = circle_points(cx, cy, r, 28)

class GlobeIcon(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas:
            self._c = Color(0.90, 0.88, 1.0, 1)
            self._l = Line(width=1.4)
            self._v = Line(width=1.1)
            self._h = Line(width=1.1)
        self.bind(pos=self._u, size=self._u)
        self._u()

    def _u(self, *a):
        if self.width <= 1:
            return
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) * 0.36
        self._l.points = circle_points(cx, cy, r, 28)
        pts = []
        for k in range(25):
            t = 2 * math.pi * k / 24
            pts += [cx + r * 0.45 * math.cos(t), cy + r * math.sin(t)]
        self._v.points = pts
        self._h.points = [cx - r, cy, cx + r, cy]

class RingPower(Widget):
    def __init__(self, on_tap=None, **kw):
        super().__init__(**kw)
        self.on_tap = on_tap
        self.state = "disconnected"
        self.angle = 0
        self._ev = None
        with self.canvas:
            self._bgc = Color(0.18, 0.12, 0.35, 0.30)
            self._bgell = Ellipse()
            self._ringsc = []
            self._rings = []
            for i in range(3):
                self._ringsc.append(Color(0.42, 0.32, 0.88, 0.22))
                self._rings.append(Line(width=dp(1.2)))
            self._acol = Color(0.30, 0.75, 1.0, 0.95)
            self._a1 = Line(width=dp(4.0))
            self._a2 = Line(width=dp(3.2))
            self._a3 = Line(width=dp(2.4))
            self._icol = Color(0.35, 0.72, 1.0, 0.7)
            self._icirc = Line(width=dp(1.8))
            self._pcol = Color(0.97, 0.96, 1.0, 1)
            self._parc = Line(width=dp(3.4))
            self._pline = Line(width=dp(3.4))
        self.bind(pos=self._layout, size=self._layout)
        self.mode_lbl = Label(text="CONNECT", font_size=sp(12), color=WHITE,
                              halign="center", valign="middle", size_hint=(None, None))
        self.add_widget(self.mode_lbl)
        self._layout()
        Clock.schedule_once(self._layout, 0)

    def start_spin(self):
        if self._ev is None:
            self._ev = Clock.schedule_interval(self._tick, 0.05)

    def stop_spin(self):
        if self._ev is not None:
            Clock.unschedule(self._ev)
            self._ev = None

    def _layout(self, *a):
        if self.width <= 1 or self.height <= 1:
            return
        cx, cy = self.center_x, self.center_y
        R = min(self.width, self.height) * 0.5
        self._bgell.pos = (cx - R * 0.95, cy - R * 0.95)
        self._bgell.size = (R * 1.9, R * 1.9)
        for i, ln in enumerate(self._rings):
            ln.points = circle_points(cx, cy, R * (0.96 - 0.16 * i), 64)
        self._icirc.points = circle_points(cx, cy, R * 0.44, 48)
        ri = R * 0.17
        iy = cy + R * 0.08
        self._parc.points = circle_points(cx, iy, ri, 30, -55, 235)
        self._pline.points = [cx, iy + ri * 0.45, cx, iy + ri * 1.45]
        lw = dp(160)
        lh = dp(24)
        self.mode_lbl.size = (lw, lh)
        self.mode_lbl.pos = (cx - lw / 2, cy - R * 0.30 - lh / 2)
        self.mode_lbl.text_size = (lw, lh)
        self._update_arcs()

    def _update_arcs(self):
        if self.width <= 1 or self.height <= 1:
            return
        cx, cy = self.center_x, self.center_y
        R = min(self.width, self.height) * 0.5
        if self.state == "connected":
            self._acol.rgba = (0.25, 0.82, 1.0, 0.95)
            self._a1.points = circle_points(cx, cy, R * 0.86, 28, self.angle, self.angle + 105)
            self._a2.points = circle_points(cx, cy, R * 0.86, 24, self.angle + 140, self.angle + 220)
            self._a3.points = circle_points(cx, cy, R * 0.74, 20, self.angle + 250, self.angle + 320)
        elif self.state == "connecting":
            self._acol.rgba = (1.0, 0.52, 0.15, 0.95)
            self._a1.points = circle_points(cx, cy, R * 0.86, 26, self.angle, self.angle + 110)
            self._a2.points = circle_points(cx, cy, R * 0.86, 20, self.angle + 150, self.angle + 215)
            self._a3.points = circle_points(cx, cy, R * 0.74, 18, self.angle + 260, self.angle + 320)
        else:
            self._acol.rgba = (0.42, 0.35, 0.85, 0.75)
            self._a1.points = circle_points(cx, cy, R * 0.86, 26, self.angle, self.angle + 85)
            self._a2.points = circle_points(cx, cy, R * 0.86, 18, self.angle + 150, self.angle + 200)
            self._a3.points = circle_points(cx, cy, R * 0.74, 16, self.angle + 270, self.angle + 315)

    def set_state(self, st):
        self.state = st
        if st == "connected":
            self.mode_lbl.text = "DISCONNECT"
        elif st == "connecting":
            self.mode_lbl.text = "CONNECTING"
        else:
            self.mode_lbl.text = "CONNECT"
        self._update_arcs()

    def _tick(self, dt):
        if self.width <= 1:
            return
        step = 2 if self.state == "disconnected" else (6 if self.state == "connecting" else 4)
        self.angle = (self.angle + step) % 360
        self._update_arcs()

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            if self.on_tap:
                self.on_tap()
            return True
        return super().on_touch_down(touch)

class LogoWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self._img = None
        self._pulse_t = 0.0
        self._pulse_ev = None
        with self.canvas.before:
            self._glow_c = Color(0.55, 0.30, 0.95, 0.18)
            self._glow_e = Ellipse()
        self.bind(pos=self._u_glow, size=self._u_glow)
        Clock.schedule_once(self._u_glow, 0)
        base = os.path.dirname(os.path.abspath(__file__))
        src = None
        for rel in ("assets/logo.png", "logo.png", "assets/apex_logo.png"):
            path = os.path.join(base, rel)
            if os.path.exists(path):
                src = path
                break
            res = resource_find(rel)
            if res:
                src = res
                break
        if src:
            self._img = Image(source=src, allow_stretch=True, keep_ratio=True,
                              size_hint=(None, None))
            self.add_widget(self._img)
            self.bind(pos=self._lay_img, size=self._lay_img)
            Clock.schedule_once(self._lay_img, 0)
            self.start_pulse()
            return
        with self.canvas:
            self._c_bg = Color(0.45, 0.22, 0.95, 1)
            self._rr = RoundedRectangle(radius=[dp(24), dp(24), dp(24), dp(24)])
            self._c_a = Color(1, 1, 1, 1)
            self._aline = Line(width=dp(6.0), joint="round")
            self._abar = Line(width=dp(6.0), joint="round")
        self.bind(pos=self._u, size=self._u)
        self._u()
        self.start_pulse()

    def start_pulse(self):
        if self._pulse_ev is None:
            self._pulse_ev = Clock.schedule_interval(self._pulse, 0.05)

    def stop_pulse(self):
        if self._pulse_ev is not None:
            Clock.unschedule(self._pulse_ev)
            self._pulse_ev = None

    def _pulse(self, dt):
        self._pulse_t += dt
        a = 0.12 + 0.08 * (0.5 + 0.5 * math.sin(self._pulse_t * 2.4))
        self._glow_c.rgba = (0.55, 0.30, 0.95, a)

    def _u_glow(self, *a):
        if self.width <= 1:
            return
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) * 0.58
        self._glow_e.pos = (cx - r, cy - r)
        self._glow_e.size = (r * 2, r * 2)

    def _lay_img(self, *a):
        if not self._img or self.width <= 1:
            return
        w = self.width * 0.62
        h = self.height * 0.82
        self._img.size = (w, h)
        self._img.pos = (self.x + (self.width - w) / 2, self.y + (self.height - h) / 2)

    def _u(self, *a):
        if self._img or self.width <= 1:
            return
        cx, cy = self.center_x, self.center_y
        s = min(self.width, self.height) * 0.24
        self._rr.pos = (cx - s * 1.3, cy - s * 1.3)
        self._rr.size = (s * 2.6, s * 2.6)
        self._aline.points = [
            cx - s * 0.75, cy - s * 0.70,
            cx, cy + s * 0.76,
            cx + s * 0.75, cy - s * 0.70,
        ]
        self._abar.points = [cx - s * 0.42, cy - s * 0.10, cx + s * 0.42, cy - s * 0.10]

class NavItem(Button):
    active_anim = NumericProperty(0.0)

    def __init__(self, icon, label_text, **kw):
        super().__init__(text=label_text, **kw)
        self.icon = icon
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = MUTED
        self.font_size = sp(11)
        self.halign = "center"
        self.valign = "bottom"
        self.padding = (0, dp(8))
        with self.canvas.after:
            self._icol = Color(*MUTED)
            self._ilines = [Line(width=1.8, joint="round") for _ in range(3)]
            self._uc = Color(0.78, 0.52, 1.0, 0)
            self._ul = Ellipse()
        self.bind(pos=self._u, size=self._u, active_anim=self._u)
        self._u()

    def _u(self, *a):
        if self.width <= 1:
            return
        self.text_size = (self.width, self.height)
        cx = self.center_x
        cy = self.top - dp(22)
        r = dp(8.5)
        L = self._ilines
        for ln in L:
            ln.points = []
        if self.icon == "home":
            L[0].points = [cx - r, cy, cx, cy + r, cx + r, cy]
            L[1].points = [cx - r * 0.7, cy, cx - r * 0.7, cy - r * 0.8,
                           cx + r * 0.7, cy - r * 0.8, cx + r * 0.7, cy]
        elif self.icon == "download":
            L[0].points = [cx, cy + r, cx, cy - r * 0.5]
            L[1].points = [cx - r * 0.55, cy, cx, cy - r * 0.5, cx + r * 0.55, cy]
            L[2].points = [cx - r * 0.8, cy - r, cx + r * 0.8, cy - r]
        elif self.icon == "vpn":
            L[0].points = [cx, cy + r, cx + r * 0.8, cy + r * 0.35, cx + r * 0.6, cy - r * 0.55,
                           cx, cy - r, cx - r * 0.6, cy - r * 0.55, cx - r * 0.8, cy + r * 0.35,
                           cx, cy + r]
        else:
            L[0].points = circle_points(cx, cy + r * 0.35, r * 0.42, 20)
            arc = []
            for k in range(13):
                ang = math.radians(180 * k / 12)
                arc += [cx + r * 0.85 * math.cos(ang),
                        cy - r * 0.30 + r * 0.62 * math.sin(ang)]
            L[1].points = arc
        w = dp(22) * self.active_anim
        h = dp(3.5) * max(0.3, self.active_anim)
        self._ul.pos = (cx - w / 2, self.y + dp(7))
        self._ul.size = (w, h)
        self._uc.rgba = (0.78, 0.52, 1.0, self.active_anim)

    def set_active(self, active):
        col = PURPLE2 if active else MUTED
        self.color = col
        self._icol.rgba = col
        try:
            Animation.cancel_all(self, "active_anim")
        except Exception:
            pass
        Animation(active_anim=1.0 if active else 0.0, d=0.15, t="out_quad").start(self)

class NavBar(BoxLayout):
    def __init__(self, on_select, **kw):
        super().__init__(orientation="horizontal", **kw)
        self._items = {}
        with self.canvas.before:
            Color(0.045, 0.035, 0.085, 0.98)
            self._rr = RoundedRectangle(radius=[dp(26), dp(26), dp(26), dp(26)])
            Color(0.50, 0.30, 0.90, 0.85)
            self._ln = Line(width=1.3)
        self.bind(pos=self._u, size=self._u)
        for name, icon, label in (("home", "home", "Home"),
                                  ("download", "download", "Download"),
                                  ("vpn", "vpn", "VPN"),
                                  ("profile", "profile", "Profile")):
            it = NavItem(icon, label)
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

class MenuItem(Button):
    def __init__(self, label_text, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(50))
        super().__init__(text=label_text, **kw)
        self.background_normal = ""
        self.background_color = (0, 0, 0, 0)
        self.color = WHITE
        self.font_size = sp(14)
        self.halign = "left"
        self.valign = "middle"
        self.padding = (dp(14), dp(6))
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

class MenuOverlay(Widget):
    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        self.opacity = 0
        self.disabled = True
        self._closing = False
        with self.canvas.before:
            self._scrim = Color(0, 0, 0, 0.62)
            self._rect = Rectangle(pos=(0, 0), size=Window.size)
        self.panel = BoxLayout(orientation="vertical", size_hint=(None, None),
                               padding=(dp(14), dp(18)), spacing=dp(8))
        with self.panel.canvas.before:
            Color(0.035, 0.030, 0.065, 0.99)
            self._prr = RoundedRectangle(radius=[0, dp(26), dp(26), 0])
            Color(0.55, 0.33, 0.98, 0.6)
            self._pln = Line(width=1.2)
        self.panel.bind(pos=self._pu, size=self._pu)
        self.add_widget(self.panel)

        header = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(70),
                         padding=(dp(10), dp(8)), spacing=dp(10))
        self.avatar = Button(text="A", background_normal="", background_color=(0, 0, 0, 0),
                             color=WHITE, size_hint=(None, 1), width=dp(50), font_size=sp(22))
        with self.avatar.canvas.before:
            self._ac = Color(0.35, 0.20, 0.70, 1)
            self._ae = Ellipse()
        self.avatar.bind(pos=self._au, size=self._au)
        header.add_widget(self.avatar)
        col = BoxLayout(orientation="vertical")
        col.add_widget(left_label("APEX BROWSER", color=WHITE, font_size=sp(14)))
        col.add_widget(left_label("Free Account", color=MUTED, font_size=sp(11)))
        header.add_widget(col)
        self.panel.add_widget(header)

        sv = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        items_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8))
        items_box.bind(minimum_height=items_box.setter("height"))
        items = [
            ("Apex Browser", lambda *a: self._go("home")),
            ("Proxy Profiles", lambda *a: self._go("vpn")),
            ("Upgrade", lambda *a: self.app.toast("Free plan - upgrade not required")),
            ("Balance", lambda *a: self.app.toast("Balance: $0.00")),
            ("Invite", lambda *a: self.app.copy_text("APEX-INVITE-4.3.1")),
            ("Gmail Sell (Locked)", lambda *a: self.app.toast("Locked")),
            ("App Update", lambda *a: self.app.toast(f"{APP_NAME} {APP_VERSION} - latest")),
            ("Saved Accounts", lambda *a: self._go("download")),
        ]
        for label, cb in items:
            it = MenuItem(label)
            it.bind(on_press=cb)
            items_box.add_widget(it)
        sv.add_widget(items_box)
        self.panel.add_widget(sv)

        self.panel.add_widget(Label(text=f"App Version {APP_VERSION}", color=MUTED, font_size=sp(11),
                                    size_hint=(1, None), height=dp(22)))
        self.bind(pos=self._u, size=self._u)
        self.bind(pos=self._panel_size, size=self._panel_size)
        Clock.schedule_once(self._u, 0)
        Clock.schedule_once(self._panel_size, 0)

    def _u(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _panel_size(self, *a):
        if self.width <= 1 or self.height <= 1:
            return
        w = self.width * 0.78
        h = self.height
        self.panel.size = (w, h)
        self.panel.y = self.y
        if self.disabled or self._closing:
            self.panel.x = self.x - w
        else:
            self.panel.x = self.x

    def _au(self, *a):
        self._ae.pos = self.avatar.pos
        self._ae.size = self.avatar.size

    def _pu(self, *a):
        self._prr.pos = self.panel.pos
        self._prr.size = self.panel.size
        self._pln.rounded_rectangle = (self.panel.x, self.panel.y, self.panel.width, self.panel.height,
                                       0, dp(26), dp(26), 0)

    def _go(self, screen):
        self.close()
        self.app.go(screen)

    def open(self):
        Animation.cancel_all(self.panel)
        Animation.cancel_all(self)
        self._closing = False
        self.disabled = False
        self.opacity = 0
        w = self.width * 0.78
        self.panel.size = (w, self.height)
        self.panel.y = self.y
        self.panel.x = self.x - w
        Animation(opacity=1, d=0.18, t="out_quad").start(self)
        Animation(x=self.x, d=0.20, t="out_cubic").start(self.panel)

    def close(self):
        if self.disabled or self._closing:
            return
        Animation.cancel_all(self.panel)
        Animation.cancel_all(self)
        self._closing = True
        anim = Animation(x=self.x - self.panel.width, d=0.16, t="in_cubic")
        anim.bind(on_complete=self._closed)
        anim.start(self.panel)
        Animation(opacity=0, d=0.16, t="in_cubic").start(self)

    def _closed(self, *a):
        self._closing = False
        self.disabled = True
        self.opacity = 0
        self._panel_size()

    def on_touch_down(self, touch):
        if self._closing:
            return True
        if self.disabled:
            return False
        if not self.panel.collide_point(*touch.pos):
            self.close()
            return True
        return super().on_touch_down(touch)

class BrowserBar(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="horizontal", size_hint=(1, None), height=dp(52),
                         padding=(dp(4), dp(6)), spacing=dp(2), pos_hint={"x": 0, "top": 1}, **kw)
        self.app = app
        self._btns = []
        with self.canvas.before:
            Color(0.05, 0.04, 0.09, 0.99)
            self._rr = RoundedRectangle(radius=[0, 0, 0, 0])
            Color(0.50, 0.30, 0.90, 0.7)
            self._ln = Line(width=1.1)
        self.bind(pos=self._u, size=self._u)
        self.opacity = 0
        self.disabled = True

        def tb(txt, cb, w=dp(34), fs=16):
            b = Button(text=txt, background_normal="", background_color=(0, 0, 0, 0),
                       color=WHITE, font_size=sp(fs), size_hint=(None, 1), width=w)
            b.bind(on_press=cb)
            b.disabled = True
            self._btns.append(b)
            return b

        self.add_widget(tb("<", lambda *a: self.app.webview_ctl.go_back()))
        self.add_widget(tb(">", lambda *a: self.app.webview_ctl.go_forward()))
        self.title_lbl = Label(text="Gmail", color=WHITE, font_size=sp(13), halign="center", valign="middle")
        self.add_widget(self.title_lbl)
        self.add_widget(tb("R", lambda *a: self.app.webview_ctl.reload(), fs=13))
        self.add_widget(tb("H", lambda *a: self.app.browser_home(), fs=13))
        self.add_widget(tb("...", lambda *a: self.app.open_browser_menu(), w=dp(40), fs=12))

    def _u(self, *a):
        self._rr.pos = self.pos
        self._rr.size = self.size
        self._ln.rounded_rectangle = (self.x, self.y, self.width, self.height, 0, 0, 0, 0)

    def set_active(self, title="Gmail"):
        def _set(dt):
            Animation.cancel_all(self)
            self.title_lbl.text = title
            for b in self._btns:
                b.disabled = False
            self.disabled = False
            self.opacity = 0
            Animation(opacity=1, d=0.15, t="out_quad").start(self)
        Clock.schedule_once(_set, 0)

    def set_inactive(self):
        def _set(dt):
            Animation.cancel_all(self)
            for b in self._btns:
                b.disabled = True
            self.disabled = True
            Animation(opacity=0, d=0.12, t="in_quad").start(self)
        Clock.schedule_once(_set, 0)

class HomeScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=(dp(18), dp(10), dp(18), dp(96)), spacing=dp(8))
        top = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46))
        menu_btn = HamburgerButton(size_hint=(None, 1), width=dp(42))
        menu_btn.bind(on_press=lambda *a: App.get_running_app().open_menu())
        top.add_widget(menu_btn)
        top.add_widget(BoxLayout())
        avatar = Button(text="A", background_normal="", background_color=(0, 0, 0, 0),
                        color=WHITE, size_hint=(None, 1), width=dp(42), font_size=sp(16))
        with avatar.canvas.before:
            self._av_c = Color(0.32, 0.22, 0.55, 1)
            self._av_e = Ellipse()
            self._av_rc = Color(0.25, 0.70, 1.0, 0.9)
            self._av_rl = Line(width=1.6)

        def _av_upd(*a):
            self._av_e.pos = avatar.pos
            self._av_e.size = avatar.size
            cx, cy = avatar.center_x, avatar.center_y
            r = min(avatar.width, avatar.height) * 0.5
            self._av_rl.points = circle_points(cx, cy, r, 32)

        avatar.bind(pos=_av_upd, size=_av_upd)
        avatar.bind(on_press=lambda *a: App.get_running_app().go("profile"))
        top.add_widget(avatar)
        root.add_widget(top)

        root.add_widget(BoxLayout(size_hint=(1, None), height=dp(6)))
        self.logo = LogoWidget(size_hint=(1, None), height=dp(120))
        root.add_widget(self.logo)

        title_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(46))
        title_row.add_widget(Label(text="APEX", color=WHITE, font_size=sp(34), bold=True, halign="center"))
        root.add_widget(title_row)
        root.add_widget(Label(text="Browser", color=PURPLE2, font_size=sp(12),
                              size_hint=(1, None), height=dp(22)))

        search_card = CardBox(bg=(0.96, 0.96, 0.98, 0.98), border=(0.85, 0.85, 0.92, 1.0),
                              radius=dp(26), orientation="horizontal", size_hint=(1, None), height=dp(52),
                              padding=(dp(12), dp(4)), spacing=dp(6))
        search_card.add_widget(SearchIcon(size_hint=(None, 1), width=dp(24)))
        self.search = TextInput(hint_text="Search or enter URL", multiline=False,
                                background_color=(0, 0, 0, 0), foreground_color=DARKTXT,
                                hint_text_color=(0.45, 0.43, 0.55, 1), cursor_color=DARKTXT,
                                size_hint=(1, 1), font_size=sp(14))
        self.search.bind(on_text_validate=lambda *a: App.get_running_app().open_url(self.search.text))
        search_card.add_widget(self.search)
        root.add_widget(search_card)

        icons = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(66), spacing=dp(8),
                          padding=(dp(2), 0))
        shortcuts = [
            ("F", (0.12, 0.42, 0.95, 1), WHITE, "https://m.facebook.com", False),
            ("Y", (0.98, 0.98, 0.98, 1), (0.92, 0.12, 0.15, 1), "https://m.youtube.com", False),
            ("G", (0.98, 0.98, 0.98, 1), (0.16, 0.60, 0.32, 1), "https://www.google.com", False),
            ("M", (0.98, 0.98, 0.98, 1), (0.90, 0.22, 0.20, 1), "https://mail.google.com/", True),
            ("I", (0.72, 0.22, 0.68, 1), WHITE, "https://www.instagram.com", False),
        ]
        for txt, bgc, fgc, url, is_gmail in shortcuts:
            btn = BrandIcon(txt, bgc, fg=fgc, size_hint=(1, 1))
            btn.bind(on_press=lambda *a, u=url, g=is_gmail: App.get_running_app().open_browse(u, gmail=g))
            icons.add_widget(btn)
        root.add_widget(icons)
        root.add_widget(BoxLayout())
        self.add_widget(root)

    def on_enter(self):
        if self.logo:
            self.logo.start_pulse()

    def on_leave(self):
        if self.logo:
            self.logo.stop_pulse()

class DownloadScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=(dp(16), dp(14), dp(16), dp(96)), spacing=dp(10))
        root.add_widget(Label(text="Saved Accounts", color=WHITE, font_size=sp(20), bold=True,
                              size_hint=(1, None), height=dp(38), halign="left"))
        self.scroll = ScrollView(size_hint=(1, 1))
        self.box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8))
        self.box.bind(minimum_height=self.box.setter("height"))
        self.scroll.add_widget(self.box)
        root.add_widget(self.scroll)
        self.add_widget(root)

    def on_enter(self):
        app = App.get_running_app()
        app.refresh_accounts()
        self.box.opacity = 0
        Animation(opacity=1, d=0.2, t="out_quad").start(self.box)

class VpnScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=(dp(14), dp(8), dp(14), dp(92)), spacing=dp(8))
        header = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44))
        back = Button(text="<", background_normal="", background_color=(0, 0, 0, 0),
                      color=WHITE, font_size=sp(20), size_hint=(None, 1), width=dp(34))
        back.bind(on_press=lambda *a: App.get_running_app().go("home"))
        header.add_widget(back)
        header.add_widget(Label(text="Apex VPN", color=WHITE, font_size=sp(19), halign="left"))
        dots = Button(text="...", background_normal="", background_color=(0, 0, 0, 0),
                      color=WHITE, font_size=sp(16), size_hint=(None, 1), width=dp(40))
        dots.bind(on_press=lambda *a: App.get_running_app().open_vpn_menu())
        header.add_widget(dots)
        root.add_widget(header)

        self.bridge_lbl = left_label("", color=ORANGE, font_size=sp(10), size_hint=(1, None), height=dp(16))
        root.add_widget(self.bridge_lbl)

        self.scroll = ScrollView(size_hint=(1, 1))
        content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(10))
        content.bind(minimum_height=content.setter("height"))

        self.ring = RingPower(size_hint=(1, None), height=dp(220),
                              on_tap=lambda: App.get_running_app().toggle_connect())
        content.add_widget(self.ring)

        pill_wrap = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(38))
        pill_wrap.add_widget(BoxLayout())
        self.status_pill = CardBox(orientation="horizontal", size_hint=(None, 1), width=dp(220),
                                   padding=(dp(14), dp(4)), bg=(0.06, 0.08, 0.10, 0.95),
                                   border=(0.30, 0.42, 0.50, 0.7), radius=dp(19))
        self.status_dot = StatusDot(size_hint=(None, 1), width=dp(18))
        self.status_lbl = Label(text="Disconnected", color=MUTED, font_size=sp(12))
        self.status_pill.add_widget(self.status_dot)
        self.status_pill.add_widget(self.status_lbl)
        pill_wrap.add_widget(self.status_pill)
        pill_wrap.add_widget(BoxLayout())
        content.add_widget(pill_wrap)

        self.ip_card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(62),
                               padding=(dp(12), dp(8)), spacing=dp(10), bg=(0.04, 0.10, 0.09, 0.95),
                               border=(0.16, 0.55, 0.42, 0.85), radius=dp(16))
        self.ip_flag = Label(text="IP", color=GREEN, font_size=sp(12), bold=True,
                             size_hint=(None, 1), width=dp(28))
        self.ip_card.add_widget(self.ip_flag)
        ip_col = BoxLayout(orientation="vertical")
        self.ip_title = left_label("Real IP:", color=GREEN, font_size=sp(11))
        self.ip_main = left_label("Not connected", color=WHITE, font_size=sp(14), bold=True)
        ip_col.add_widget(self.ip_title)
        ip_col.add_widget(self.ip_main)
        self.ip_card.add_widget(ip_col)
        content.add_widget(self.ip_card)

        select_btn = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(54),
                             padding=(dp(14), dp(6)), spacing=dp(10), radius=dp(24))
        select_btn.add_widget(left_label("Select Server Profile", color=WHITE, font_size=sp(14)))
        plus_btn = PillButton(text="+", size_hint=(None, 1), width=dp(40), font_size=sp(18),
                              bg=(0.10, 0.10, 0.20, 1), border=(0.30, 0.55, 0.90, 0.9), radius=dp(20))
        plus_btn.bind(on_press=lambda *a: App.get_running_app().show_form(new=True))
        select_btn.add_widget(plus_btn)

        def _sel_touch(inst, touch):
            if not inst.collide_point(*touch.pos):
                return False
            if plus_btn.collide_point(*touch.pos):
                return False
            App.get_running_app().show_form(new=True)
            return True

        select_btn.bind(on_touch_down=_sel_touch)
        content.add_widget(select_btn)

        self.form_holder = BoxLayout(orientation="vertical", size_hint=(1, None), height=0)
        content.add_widget(self.form_holder)

        self.form_card = CardBox(orientation="vertical", size_hint=(1, None), height=dp(400),
                                 padding=(dp(12), dp(10)), spacing=dp(8), border=(0.25, 0.55, 0.90, 0.85))

        self.f_name = self._mk_input("Profile Name")
        self.f_country = self._mk_input("Country Code (US, BD, BR)")
        host_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44), spacing=dp(8))
        self.f_host = self._mk_input("Server Host / IP")
        self.f_port = self._mk_input("Port", text="1080", width=dp(86))
        host_row.add_widget(self.f_host)
        host_row.add_widget(self.f_port)
        self.f_user = self._mk_input("Username (Optional)")
        self.f_pass = self._mk_input("Password (Optional)", password=True)

        scheme_row = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(38), spacing=dp(8))
        scheme_row.add_widget(left_label("Scheme:", color=MUTED, font_size=sp(11), size_hint=(None, 1), width=dp(64)))
        self.scheme = "socks5"
        self.btn_socks = PillButton(text="SOCKS5", size_hint=(1, 1), font_size=sp(11),
                                    bg=(0.22, 0.42, 0.85, 1), radius=dp(15))
        self.btn_http = PillButton(text="HTTP", size_hint=(1, 1), font_size=sp(11),
                                   bg=(0.10, 0.09, 0.18, 1), radius=dp(15))
        self.btn_socks.bind(on_press=lambda *a: App.get_running_app().set_scheme("socks5"))
        self.btn_http.bind(on_press=lambda *a: App.get_running_app().set_scheme("http"))
        scheme_row.add_widget(self.btn_socks)
        scheme_row.add_widget(self.btn_http)

        self.ping_lbl = left_label("", color=CYAN, font_size=sp(11), size_hint=(1, None), height=dp(20))

        form_btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44), spacing=dp(10))
        self.ping_btn = PillButton(text="Test Ping", font_size=sp(12), bg=(0.09, 0.10, 0.20, 1),
                                   border=(0.25, 0.45, 0.80, 0.7), radius=dp(18))
        self.ping_btn.bind(on_press=lambda *a: App.get_running_app().test_ping())
        self.save_btn = PillButton(text="Save & Add", font_size=sp(12), bg=(0.16, 0.56, 0.98, 1),
                                   border=(0.50, 0.80, 1.0, 0.8), radius=dp(18))
        self.save_btn.bind(on_press=lambda *a: App.get_running_app().save_form())
        form_btns.add_widget(self.ping_btn)
        form_btns.add_widget(self.save_btn)

        self.form_card.add_widget(self.f_name)
        self.form_card.add_widget(self.f_country)
        self.form_card.add_widget(host_row)
        self.form_card.add_widget(self.f_user)
        self.form_card.add_widget(self.f_pass)
        self.form_card.add_widget(scheme_row)
        self.form_card.add_widget(self.ping_lbl)
        self.form_card.add_widget(form_btns)

        self.list_box = BoxLayout(orientation="vertical", size_hint=(1, None), spacing=dp(8))
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        content.add_widget(self.list_box)

        add_another = PillButton(text="+  Add Another Server Profile", size_hint=(1, None), height=dp(44),
                                 font_size=sp(12), bg=(0.055, 0.045, 0.105, 0.95),
                                 border=(0.25, 0.55, 0.90, 0.7), radius=dp(20))
        add_another.bind(on_press=lambda *a: App.get_running_app().show_form(new=True))
        content.add_widget(add_another)

        self.scroll.add_widget(content)
        root.add_widget(self.scroll)
        self.add_widget(root)

    def _mk_input(self, hint, text="", password=False, width=None):
        kw = dict(hint_text=hint, text=text, multiline=False, password=password,
                  background_color=(0.055, 0.060, 0.115, 1), foreground_color=WHITE,
                  hint_text_color=(0.48, 0.46, 0.62, 1), cursor_color=CYAN, font_size=sp(12),
                  size_hint=(1, None), height=dp(42))
        if width is not None:
            kw["size_hint_x"] = None
            kw["width"] = width
        return TextInput(**kw)

    def on_enter(self):
        app = App.get_running_app()
        app.refresh_vpn_ui()
        self.ring.start_spin()

    def on_leave(self):
        self.ring.stop_spin()

class ProfileScreen(Screen):
    def __init__(self, **kw):
        super().__init__(**kw)
        root = BoxLayout(orientation="vertical", padding=(dp(16), dp(14), dp(16), dp(96)), spacing=dp(10))
        root.add_widget(Label(text="Profile", color=WHITE, font_size=sp(22), bold=True,
                              size_hint=(1, None), height=dp(38), halign="left"))
        card = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(84),
                       padding=(dp(12), dp(10)), spacing=dp(12))
        avatar = Button(text="A", background_normal="", background_color=(0, 0, 0, 0),
                        color=WHITE, size_hint=(None, 1), width=dp(56), font_size=sp(24))
        with avatar.canvas.before:
            self._ac = Color(0.35, 0.22, 0.68, 1)
            self._ae = Ellipse()
            self._rc = Color(0.78, 0.55, 1.0, 0.8)
            self._rl = Line(width=1.5)
        avatar.bind(pos=self._au, size=self._au)
        self._avatar = avatar
        card.add_widget(avatar)
        col = BoxLayout(orientation="vertical")
        col.add_widget(left_label("APEX BROWSER", color=WHITE, font_size=sp(15)))
        col.add_widget(left_label("Free Account", color=MUTED, font_size=sp(11)))
        card.add_widget(col)
        root.add_widget(card)

        items = [
            ("Proxy Profiles", lambda: App.get_running_app().go("vpn")),
            ("Saved Accounts", lambda: App.get_running_app().go("download")),
            ("Generate Identity", lambda: App.get_running_app().show_identity_modal()),
            ("Test Ping (selected proxy)", lambda: App.get_running_app().test_selected_ping()),
        ]
        for label, cb in items:
            b = PillButton(text=label, size_hint=(1, None), height=dp(50), font_size=sp(13),
                           bg=(0.07, 0.06, 0.13, 0.95), border=(0.45, 0.28, 0.82, 0.6))
            b.bind(on_press=lambda *a, f=cb: f())
            root.add_widget(b)

        root.add_widget(BoxLayout())
        root.add_widget(Label(text=f"{APP_NAME} {APP_VERSION}", color=MUTED, font_size=sp(11),
                              size_hint=(1, None), height=dp(24)))
        self.add_widget(root)

    def _au(self, *a):
        self._ae.pos = self._avatar.pos
        self._ae.size = self._avatar.size
        cx, cy = self._avatar.center_x, self._avatar.center_y
        r = min(self._avatar.width, self._avatar.height) * 0.5
        self._rl.points = circle_points(cx, cy, r, 32)

class ApexApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.forwarder = None
        self.webview_ctl = WebViewCtl()
        self.proxy_mode = "none"
        self.profiles = []
        self.selected_idx = -1
        self.editing_idx = -1
        self.connected = False
        self.connecting = False
        self.connect_gen = 0
        self._conn_lock = threading.Lock()
        self.telemetry = None
        self.phase = "idle"
        self.accounts = []
        self.log_lines = []
        self.data_dir = "."
        self.screens = {}
        self.vpn_screen = None
        self.download_screen = None
        self.home_screen = None
        self.profile_screen = None
        self._stealth_gen = 0
        self._stealth_event = None
        self._stealth_inflight = False
        self._stealth_inflight_ts = 0.0
        self._modals = []
        self._toast_modal = None
        self.browser_shield = None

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

        self.forwarder = Forwarder()
        port = self.forwarder.start()
        self.proxy_mode = apply_webview_proxy(port)
        self.load_profiles()
        self.load_accounts()
        self.forwarder.set_upstream(None)

        root = FloatLayout()
        with root.canvas.before:
            self._bg_col = Color(1, 1, 1, 1)
            self._bg_tex = make_bg_texture()
            self._bg_rect = Rectangle(texture=self._bg_tex, pos=(0, 0), size=Window.size)

        def _resize(*a):
            self._bg_rect.pos = (0, 0)
            self._bg_rect.size = Window.size
        Window.bind(size=_resize)

        self.sm = ScreenManager(transition=SlideTransition(duration=0.18, direction="left"))
        self.home_screen = HomeScreen(name="home")
        self.vpn_screen = VpnScreen(name="vpn")
        self.download_screen = DownloadScreen(name="download")
        self.profile_screen = ProfileScreen(name="profile")
        for s in (self.home_screen, self.vpn_screen, self.download_screen, self.profile_screen):
            self.sm.add_widget(s)
            self.screens[s.name] = s
        root.add_widget(self.sm)

        self.browser_shield = Widget(size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
        self.browser_shield.bind(on_touch_down=self._shield_touch)
        root.add_widget(self.browser_shield)

        self.nav = NavBar(on_select=self.go, size_hint=(0.96, None), height=dp(66),
                          pos_hint={"x": 0.02, "y": 0.008})
        root.add_widget(self.nav)

        self.menu = MenuOverlay(self, size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
        root.add_widget(self.menu)

        self.browser_bar = BrowserBar(self)
        root.add_widget(self.browser_bar)

        Window.bind(on_keyboard=self._on_keyboard)

        self.log(f"{APP_NAME} {APP_VERSION} | proxy: {self.proxy_mode}")
        if self.proxy_mode not in ("androidx",):
            self.log(f"proxy bridge unavailable: {_PROXY_ERROR[:120]}")
        self.refresh_vpn_ui()
        Clock.schedule_once(lambda dt: self.home_screen.logo.start_pulse(), 0)
        return root

    def _shield_touch(self, inst, touch):
        return self.phase == "browse"

    def _on_keyboard(self, window, key, *args):
        if key == 27:
            if self._modals:
                try:
                    self._modals[-1].dismiss()
                except Exception:
                    pass
                return True
            if self.phase == "browse":
                if self.webview_ctl.can_go_back():
                    self.webview_ctl.go_back()
                else:
                    self.close_browser()
                return True
            if not self.menu.disabled:
                self.menu.close()
                return True
            if self.sm.current != "home":
                self.go("home")
                return True
        return False

    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self.log_lines.append(line)
        print(line)

    def _modal_opened(self, modal):
        if getattr(modal, "_apex_counted", False):
            return
        modal._apex_counted = True
        self._modals.append(modal)
        if self.phase == "browse":
            self.webview_ctl.set_visible(False)

    def _modal_closed(self, modal):
        if not getattr(modal, "_apex_counted", False):
            return
        modal._apex_counted = False
        try:
            self._modals.remove(modal)
        except Exception:
            pass
        if not self._modals and self.phase == "browse":
            self.webview_ctl.set_visible(True)

    def toast(self, msg):
        self.log(msg)
        if self._toast_modal is not None:
            try:
                self._toast_modal.dismiss()
            except Exception:
                pass
        modal, card, wrap = self._make_modal("Notice", height=0.36)
        lbl = Label(text=msg, color=WHITE, font_size=sp(13), halign="center", valign="middle")
        lbl.bind(size=lambda inst, s: setattr(inst, "text_size", (s[0] - dp(10), s[1])))
        card.add_widget(lbl)
        b = PillButton(text="OK", size_hint=(1, None), height=dp(42), font_size=sp(12))
        b.bind(on_press=lambda *a: modal.dismiss())
        card.add_widget(b)
        self._toast_modal = modal

        def _clear(*a, m=modal):
            if self._toast_modal is m:
                self._toast_modal = None
        modal.bind(on_dismiss=_clear)
        modal.open()

    def copy_text(self, txt):
        try:
            Clipboard.copy(txt)
        except Exception:
            pass
        self.toast("Copied to clipboard")

    def profiles_path(self):
        return os.path.join(self.data_dir, "profiles.json")

    def accounts_path(self):
        return os.path.join(self.data_dir, "accounts.json")

    def load_profiles(self):
        raw = read_json(self.profiles_path(), [])
        self.profiles = []
        if isinstance(raw, list):
            for p in raw:
                if isinstance(p, dict) and p.get("host"):
                    self.profiles.append(p)
        self.selected_idx = 0 if self.profiles else -1

    def save_profiles(self):
        write_json_atomic(self.profiles_path(), self.profiles)

    def load_accounts(self):
        raw = read_json(self.accounts_path(), [])
        self.accounts = raw if isinstance(raw, list) else []

    def save_accounts(self):
        write_json_atomic(self.accounts_path(), self.accounts)

    def go(self, name):
        if self.phase == "browse":
            self.close_browser()
        if name not in self.screens:
            name = "home"
        order = {"home": 0, "download": 1, "vpn": 2, "profile": 3}
        cur = self.sm.current
        if cur == name:
            self.nav.set_active(name)
            return
        if cur in order and name in order:
            self.sm.transition.direction = "left" if order[name] > order[cur] else "right"
        else:
            self.sm.transition.direction = "left"
        self.sm.current = name
        self.nav.set_active(name)
        if name == "vpn":
            self.refresh_vpn_ui()
        elif name == "download":
            self.refresh_accounts()

    def open_menu(self):
        if self.phase == "idle":
            self.menu.open()

    def build_stealth_profile_js(self):
        tele = self.telemetry or {}
        prof = {
            "lat": tele.get("lat", 0.0) if tele else 0.0,
            "lng": tele.get("lng", 0.0) if tele else 0.0,
            "tz": tele.get("timezone", "UTC") if tele else "UTC",
        }
        return "window.__ACTIVE_PROFILE__=" + json.dumps(prof, ensure_ascii=True) + ";"

    def _reinject_stealth(self):
        if self.phase != "browse" or self.webview_ctl.webview is None:
            return
        self.webview_ctl.eval_js(self.build_stealth_profile_js())

    def _start_stealth(self):
        self._stealth_gen += 1
        gen = self._stealth_gen
        self._stealth_inflight = False
        self._stealth_inflight_ts = 0.0
        if self._stealth_event:
            self._stealth_event.cancel()
            self._stealth_event = None
        for delay in (0.3, 0.7, 1.2, 1.8, 2.5):
            Clock.schedule_once(lambda dt, g=gen: self._stealth_tick(g), delay)
        self._stealth_event = Clock.schedule_interval(lambda dt: self._stealth_tick(gen), 1.0)

    def _stop_stealth(self):
        self._stealth_gen += 1
        if self._stealth_event:
            self._stealth_event.cancel()
            self._stealth_event = None
        self._stealth_inflight = False

    def _stealth_tick(self, gen):
        if gen != self._stealth_gen or self.phase != "browse" or self.webview_ctl.webview is None:
            return False
        if self._stealth_inflight:
            if time.time() - self._stealth_inflight_ts > 3.0:
                self._stealth_inflight = False
            else:
                return True
        self._stealth_inflight = True
        self._stealth_inflight_ts = time.time()
        check = "(function(){try{return (window.__apex_stealth_applied?'1':'0');}catch(e){return '0';}})()"
        self.webview_ctl.eval_js(
            check,
            lambda v: Clock.schedule_once(lambda dt: self._on_stealth_check(gen, v), 0)
        )
        return True

    def _on_stealth_check(self, gen, val):
        self._stealth_inflight = False
        if gen != self._stealth_gen or self.phase != "browse" or self.webview_ctl.webview is None:
            return
        s = str(val or "")
        if "1" in s:
            return
        self.webview_ctl.eval_js(self.build_stealth_profile_js() + STEALTH_JS + AUTO_SKIP_JS)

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

    def open_browse(self, url, gmail=False):
        if self.phase == "browse" and self.webview_ctl.webview is not None:
            self.webview_ctl.load_url(url)
            self.browser_bar.set_active("Gmail" if gmail else urllib.parse.urlparse(url).hostname)
            self._start_stealth()
            return
        if gmail and self.sm.current != "home":
            self.go("home")
        try:
            self.webview_ctl.create(top_px=dp(52), bottom_px=dp(80))
        except Exception as e:
            self.log(f"webview create failed: {e}")
            self.toast(f"WebView error: {e}")
            return
        if self.webview_ctl.webview is None:
            self.toast("WebView unavailable")
            return
        self.phase = "browse"
        try:
            self.sm.opacity = 0
        except Exception:
            pass
        self.webview_ctl.load_url(url)
        self.browser_bar.set_active("Gmail" if gmail else urllib.parse.urlparse(url).hostname)
        self._start_stealth()

    def browser_home(self):
        self.webview_ctl.load_url("https://www.google.com/")

    def close_browser(self):
        if self.phase != "browse":
            return
        self.phase = "idle"
        self._stop_stealth()
        try:
            self.sm.opacity = 1
        except Exception:
            pass
        self.webview_ctl.destroy()
        self.browser_bar.set_inactive()

    def clear_browser_session(self):
        if self.webview_ctl.webview is None:
            self.toast("Open browser first")
            return
        url = self.webview_ctl.get_url() or SIGNUP_URL
        self.webview_ctl.clear_session()
        self.toast("Session cleared")
        Clock.schedule_once(lambda dt: self.webview_ctl.load_url(url), 0.9)

    def open_browser_menu(self):
        modal, card, wrap = self._make_modal("Browser", height=0.68)
        btn = PillButton(text="Generate Identity (copy)", size_hint=(1, None), height=dp(46), font_size=sp(12))
        btn.bind(on_press=lambda *a: (modal.dismiss(), self.show_identity_modal()))
        card.add_widget(btn)
        btn2 = PillButton(text="Open Gmail Create Account", size_hint=(1, None), height=dp(46), font_size=sp(12))
        btn2.bind(on_press=lambda *a: (modal.dismiss(), self.open_browse(SIGNUP_URL, gmail=True)))
        card.add_widget(btn2)
        btn3 = PillButton(text="Save Account Credentials", size_hint=(1, None), height=dp(46), font_size=sp(12))
        btn3.bind(on_press=lambda *a: (modal.dismiss(), self.show_save_account_modal()))
        card.add_widget(btn3)
        btn4 = PillButton(text="Clear Session / Cookies", size_hint=(1, None), height=dp(46), font_size=sp(12))
        btn4.bind(on_press=lambda *a: (modal.dismiss(), self.clear_browser_session()))
        card.add_widget(btn4)
        btn5 = PillButton(text="Close Browser", size_hint=(1, None), height=dp(46), font_size=sp(12),
                          bg=(0.45, 0.10, 0.16, 1))
        btn5.bind(on_press=lambda *a: (modal.dismiss(), self.close_browser()))
        card.add_widget(btn5)
        modal.open()

    def refresh_vpn_ui(self):
        vs = self.vpn_screen
        if not vs:
            return
        vs.ring.set_state("connecting" if self.connecting else ("connected" if self.connected else "disconnected"))
        if self.connecting:
            vs.status_dot.set_color(ORANGE)
            vs.status_lbl.text = "Connecting..."
            vs.status_lbl.color = WHITE
        elif self.connected and self.telemetry:
            t = self.telemetry
            vs.status_dot.set_color(GREEN)
            vs.status_lbl.text = f"Connected | {t.get('latency', 0)} ms"
            vs.status_lbl.color = GREEN
        else:
            vs.status_dot.set_color(MUTED)
            vs.status_lbl.text = "Disconnected"
            vs.status_lbl.color = MUTED

        if self.connected and self.telemetry:
            t = self.telemetry
            vs.ip_flag.text = "IP"
            vs.ip_title.text = f"Real IP:  {t.get('country','')}"
            vs.ip_main.text = t.get("ip", "")
        else:
            vs.ip_flag.text = "IP"
            vs.ip_title.text = "Real IP:"
            vs.ip_main.text = "Not connected"

        if self.proxy_mode != "androidx":
            vs.bridge_lbl.text = f"Proxy bridge: {self.proxy_mode} fallback (WebView may bypass)"
        else:
            vs.bridge_lbl.text = ""

        vs.list_box.clear_widgets()
        for i, p in enumerate(self.profiles):
            selected = (i == self.selected_idx)
            row = CardBox(orientation="horizontal", size_hint=(1, None), height=dp(62),
                          padding=(dp(12), dp(8)), spacing=dp(10),
                          border=(0.55, 0.35, 1.0, 0.95) if selected else (0.30, 0.55, 0.90, 0.55))
            row.add_widget(GlobeIcon(size_hint=(None, 1), width=dp(28)))
            col = BoxLayout(orientation="vertical")
            cc = p.get("country_code", "")
            title = f"{p.get('name','Profile')}" + (f" ({cc})" if cc else "")
            col.add_widget(left_label(title, color=WHITE, font_size=sp(13)))
            col.add_widget(left_label(f"{p.get('scheme','socks5').upper()} | {p.get('host','')}:{p.get('port',0)}",
                                      color=MUTED, font_size=sp(11)))
            row.add_widget(col)
            edit_btn = PillButton(text="EDIT", size_hint=(None, 1), width=dp(52),
                                  font_size=sp(10), radius=dp(14),
                                  bg=(0.12, 0.10, 0.24, 1), border=(0.45, 0.28, 0.82, 0.6))
            edit_btn.bind(on_press=lambda *a, idx=i: self.show_form(edit_idx=idx))
            row.add_widget(edit_btn)
            row._edit_btn = edit_btn
            row.add_widget(Dot(selected=selected, size_hint=(None, 1), width=dp(24)))
            row.bind(on_touch_down=lambda inst, touch, idx=i: self._profile_touch(inst, touch, idx))
            vs.list_box.add_widget(row)

    def _profile_touch(self, inst, touch, idx):
        if not inst.collide_point(*touch.pos):
            return False
        eb = getattr(inst, "_edit_btn", None)
        if eb is not None and eb.collide_point(*touch.pos):
            return False
        if self.connected or self.connecting:
            self.toast("Disconnect first to switch profile")
            return True
        self.selected_idx = idx
        self.refresh_vpn_ui()
        return True

    def disconnect_vpn(self):
        with self._conn_lock:
            self.connect_gen += 1
            self.connecting = False
            self.connected = False
            self.telemetry = None
            self.forwarder.set_upstream(None)
        self.refresh_vpn_ui()
        self._reinject_stealth()

    def toggle_connect(self):
        if self.connecting:
            self.disconnect_vpn()
            return
        if self.connected:
            self.disconnect_vpn()
            return
        if not self.profiles or self.selected_idx < 0:
            self.toast("Add a proxy profile first")
            return
        entry = self.profiles[self.selected_idx]
        with self._conn_lock:
            self.connect_gen += 1
            gen = self.connect_gen
            self.connecting = True
            self.connected = False
            self.telemetry = None
        self.refresh_vpn_ui()
        threading.Thread(target=self._connect_thread, args=(entry, gen), daemon=True).start()

    def _connect_thread(self, entry, gen):
        with self._conn_lock:
            if gen != self.connect_gen:
                return
            self.forwarder.set_upstream(entry)
        try:
            tele = fetch_telemetry(self.forwarder.port, timeout=18)
            Clock.schedule_once(lambda dt: self._connect_done(tele, gen), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: self._connect_fail(str(e), gen), 0)

    def _connect_done(self, tele, gen):
        with self._conn_lock:
            if gen != self.connect_gen:
                return
            self.connecting = False
            self.connected = True
            self.telemetry = tele
        self.refresh_vpn_ui()
        self._reinject_stealth()
        self.log(f"connected {tele.get('country')} {tele.get('ip')} {tele.get('latency')}ms")

    def _connect_fail(self, err, gen):
        with self._conn_lock:
            if gen != self.connect_gen:
                return
            self.connecting = False
            self.connected = False
            self.telemetry = None
            self.forwarder.set_upstream(None)
        self.refresh_vpn_ui()
        self.toast(f"Connect failed: {err[:90]}")

    def set_scheme(self, scheme):
        vs = self.vpn_screen
        if not vs:
            return
        vs.scheme = scheme
        if scheme == "socks5":
            vs.btn_socks.bg = (0.22, 0.42, 0.85, 1)
            vs.btn_http.bg = (0.10, 0.09, 0.18, 1)
        else:
            vs.btn_http.bg = (0.22, 0.42, 0.85, 1)
            vs.btn_socks.bg = (0.10, 0.09, 0.18, 1)
        vs.btn_socks._apply_press()
        vs.btn_http._apply_press()

    def show_form(self, new=False, edit_idx=-1):
        vs = self.vpn_screen
        if not vs:
            return
        if new:
            self.editing_idx = -1
            vs.f_name.text = ""
            vs.f_country.text = ""
            vs.f_host.text = ""
            vs.f_port.text = "1080"
            vs.f_user.text = ""
            vs.f_pass.text = ""
            self.set_scheme("socks5")
            vs.ping_lbl.text = ""
            vs.save_btn.text = "Save & Add"
        else:
            if edit_idx < 0 or edit_idx >= len(self.profiles):
                return
            p = self.profiles[edit_idx]
            self.editing_idx = edit_idx
            vs.f_name.text = p.get("name", "")
            vs.f_country.text = p.get("country_code", "")
            vs.f_host.text = p.get("host", "")
            vs.f_port.text = str(p.get("port", 1080))
            vs.f_user.text = p.get("user", "")
            vs.f_pass.text = p.get("pass", "")
            self.set_scheme(p.get("scheme", "socks5"))
            vs.ping_lbl.text = ""
            vs.save_btn.text = "Save Changes"
        Animation.cancel_all(vs.form_card)
        if vs.form_card.parent is None:
            vs.form_holder.add_widget(vs.form_card)
        vs.form_holder.height = dp(400)
        vs.form_card.opacity = 0
        Animation(opacity=1, d=0.18, t="out_quad").start(vs.form_card)

    def collapse_form(self):
        vs = self.vpn_screen
        if not vs:
            return
        Animation.cancel_all(vs.form_card)
        if vs.form_card.parent is not None:
            vs.form_holder.remove_widget(vs.form_card)
        vs.form_holder.height = 0
        self.editing_idx = -1

    def _read_form(self):
        vs = self.vpn_screen
        name = (vs.f_name.text or "").strip() or "Profile"
        cc = (vs.f_country.text or "").strip().upper()[:2]
        host = (vs.f_host.text or "").strip()
        try:
            port = int((vs.f_port.text or "1080").strip() or 1080)
        except Exception:
            port = 1080
        user = (vs.f_user.text or "").strip()
        pw = (vs.f_pass.text or "").strip()
        return {
            "name": name,
            "country_code": cc,
            "host": host,
            "port": port,
            "user": user,
            "pass": pw,
            "scheme": vs.scheme,
        }

    def save_form(self):
        vs = self.vpn_screen
        if not vs:
            return
        p = self._read_form()
        if not p["host"]:
            self.toast("Host / IP required")
            return
        editing = self.editing_idx >= 0 and self.editing_idx < len(self.profiles)
        was_active = editing and (self.editing_idx == self.selected_idx)
        if editing:
            self.profiles[self.editing_idx] = p
            new_idx = self.editing_idx
        else:
            self.profiles.append(p)
            new_idx = len(self.profiles) - 1
        self.save_profiles()
        if self.connected or self.connecting:
            if was_active:
                self.disconnect_vpn()
                self.toast("Profile updated - reconnect")
        else:
            self.selected_idx = new_idx
            self.forwarder.set_upstream(None)
        self.collapse_form()
        self.refresh_vpn_ui()

    def test_ping(self):
        vs = self.vpn_screen
        if not vs:
            return
        p = self._read_form()
        if not p["host"]:
            self.toast("Host / IP required")
            return
        vs.ping_lbl.text = "Testing..."
        vs.ping_lbl.color = CYAN

        def _th():
            try:
                tele = test_proxy_entry(p, timeout=14)
                Clock.schedule_once(lambda dt: self._ping_done(tele), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self._ping_fail(str(e)), 0)

        threading.Thread(target=_th, daemon=True).start()

    def _ping_done(self, tele):
        vs = self.vpn_screen
        if not vs:
            return
        vs.ping_lbl.text = f"Ping OK | {tele.get('latency',0)} ms | {tele.get('country','')}"
        vs.ping_lbl.color = GREEN

    def _ping_fail(self, err):
        vs = self.vpn_screen
        if not vs:
            return
        vs.ping_lbl.text = f"Ping failed: {err[:60]}"
        vs.ping_lbl.color = DANGER

    def test_selected_ping(self):
        if not self.profiles or self.selected_idx < 0:
            self.toast("No profile selected")
            return
        p = self.profiles[self.selected_idx]
        self.go("vpn")
        self.show_form(edit_idx=self.selected_idx)
        vs = self.vpn_screen
        if vs:
            vs.ping_lbl.text = "Testing..."
            vs.ping_lbl.color = CYAN

        def _th():
            try:
                tele = test_proxy_entry(p, timeout=14)
                Clock.schedule_once(lambda dt: self._ping_done(tele), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self._ping_fail(str(e)), 0)

        threading.Thread(target=_th, daemon=True).start()

    def open_vpn_menu(self):
        modal, card, wrap = self._make_modal("VPN Options", height=0.42)
        b1 = PillButton(text="Disconnect / Reset Proxy", size_hint=(1, None), height=dp(44), font_size=sp(12))
        b1.bind(on_press=lambda *a: (modal.dismiss(), self.disconnect_vpn()))
        b2 = PillButton(text="Add New Proxy", size_hint=(1, None), height=dp(44), font_size=sp(12))
        b2.bind(on_press=lambda *a: (modal.dismiss(), self.show_form(new=True)))
        b3 = PillButton(text="Close", size_hint=(1, None), height=dp(44), font_size=sp(12),
                        bg=(0.10, 0.09, 0.18, 1))
        b3.bind(on_press=lambda *a: modal.dismiss())
        card.add_widget(b1)
        card.add_widget(b2)
        card.add_widget(b3)
        modal.open()

    def show_identity_modal(self):
        ident = gen_identity()
        text = (
            f"Name: {ident['firstName']} {ident['lastName']}\n"
            f"DOB: {ident['birthDay']}/{ident['birthMonth']}/{ident['birthYear']} ({ident['gender']})\n"
            f"Username: {ident['username']}\n"
            f"Password: {ident['password']}\n"
            f"Email: {ident['email']}"
        )
        try:
            Clipboard.copy(text)
        except Exception:
            pass
        modal, card, wrap = self._make_modal("Generated Identity (copied)", height=0.56)
        lbl = Label(text=text, color=WHITE, font_size=sp(12), halign="left", valign="top")
        lbl.bind(size=lambda inst, s: setattr(inst, "text_size", (s[0], None)))
        card.add_widget(lbl)
        b = PillButton(text="Copy Again", size_hint=(1, None), height=dp(42), font_size=sp(12))
        b.bind(on_press=lambda *a: self.copy_text(text))
        card.add_widget(b)
        b2 = PillButton(text="Close", size_hint=(1, None), height=dp(42), font_size=sp(12),
                        bg=(0.10, 0.09, 0.18, 1))
        b2.bind(on_press=lambda *a: modal.dismiss())
        card.add_widget(b2)
        modal.open()

    def show_save_account_modal(self):
        modal, card, wrap = self._make_modal("Save Account", height=0.66)
        f_email = TextInput(hint_text="email@gmail.com", multiline=False,
                            background_color=(0.055, 0.06, 0.11, 1), foreground_color=WHITE,
                            cursor_color=CYAN, size_hint=(1, None), height=dp(44), font_size=sp(13))
        f_pass = TextInput(hint_text="password", multiline=False,
                           background_color=(0.055, 0.06, 0.11, 1), foreground_color=WHITE,
                           cursor_color=CYAN, size_hint=(1, None), height=dp(44), font_size=sp(13))
        f_rec = TextInput(hint_text="recovery email (optional)", multiline=False,
                          background_color=(0.055, 0.06, 0.11, 1), foreground_color=WHITE,
                          cursor_color=CYAN, size_hint=(1, None), height=dp(44), font_size=sp(13))
        card.add_widget(f_email)
        card.add_widget(f_pass)
        card.add_widget(f_rec)

        def save(*a):
            email = (f_email.text or "").strip()
            pw = (f_pass.text or "").strip()
            if not email or not pw:
                self.toast("Email & password required")
                return
            rec = {
                "email": email,
                "password": pw,
                "recoveryEmail": (f_rec.text or "").strip(),
                "createdAt": datetime.utcnow().isoformat() + "Z",
                "exitCountry": (self.telemetry or {}).get("country", ""),
                "proxyUsed": (self.telemetry or {}).get("ip", ""),
            }
            self.accounts.append(rec)
            self.save_accounts()
            self.refresh_accounts()
            modal.dismiss()
            self.toast("Account saved")

        btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(44), spacing=dp(8))
        c = PillButton(text="Cancel", font_size=sp(12), bg=(0.10, 0.09, 0.18, 1))
        c.bind(on_press=lambda *a: modal.dismiss())
        s = PillButton(text="Save", font_size=sp(12), bg=(0.16, 0.56, 0.98, 1))
        s.bind(on_press=save)
        btns.add_widget(c)
        btns.add_widget(s)
        card.add_widget(btns)
        modal.open()

    def refresh_accounts(self):
        ds = self.download_screen
        if not ds:
            return
        ds.box.clear_widgets()
        if not self.accounts:
            ds.box.add_widget(Label(text="No saved accounts yet", color=MUTED, font_size=sp(12),
                                    size_hint=(1, None), height=dp(40)))
            return
        for rec in reversed(self.accounts[-80:]):
            row = CardBox(orientation="vertical", size_hint=(1, None), height=dp(112),
                          padding=(dp(12), dp(8)), spacing=dp(2))
            l1 = left_label(rec.get("email", ""), color=WHITE, font_size=sp(12),
                            size_hint=(1, None), height=dp(18), shorten=True)
            l2 = left_label(f"pass: {rec.get('password','')}", color=MUTED, font_size=sp(11),
                            size_hint=(1, None), height=dp(18), shorten=True)
            l3 = left_label(f"rec: {rec.get('recoveryEmail','')} | {rec.get('exitCountry','')}",
                            color=MUTED, font_size=sp(10), size_hint=(1, None), height=dp(18), shorten=True)
            row.add_widget(l1)
            row.add_widget(l2)
            row.add_widget(l3)
            btns = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(32), spacing=dp(6))
            b1 = PillButton(text="Copy Email", font_size=sp(10), radius=dp(14),
                            bg=(0.12, 0.10, 0.24, 1))
            b1.bind(on_press=lambda *a, e=rec.get("email", ""): self.copy_text(e))
            b2 = PillButton(text="Copy Pass", font_size=sp(10), radius=dp(14),
                            bg=(0.12, 0.10, 0.24, 1))
            b2.bind(on_press=lambda *a, p=rec.get("password", ""): self.copy_text(p))
            btns.add_widget(b1)
            btns.add_widget(b2)
            row.add_widget(btns)
            ds.box.add_widget(row)

    def _make_modal(self, title, height=0.72):
        modal = ModalView(size_hint=(1, 1), background_color=(0, 0, 0, 0), auto_dismiss=True)
        wrap = FloatLayout()
        bg_rect = None
        with wrap.canvas.before:
            Color(0, 0, 0, 0.6)
            bg_rect = Rectangle(pos=(0, 0), size=Window.size)

        def _upd_wrap(inst, *args, r=bg_rect):
            r.pos = inst.pos
            r.size = inst.size

        wrap.bind(pos=_upd_wrap, size=_upd_wrap)
        card = CardBox(orientation="vertical", size_hint=(0.92, height),
                       pos_hint={"center_x": 0.5, "center_y": 0.5},
                       padding=(dp(14), dp(12)), spacing=dp(8))
        card.add_widget(Label(text=title, color=WHITE, font_size=sp(16), bold=True,
                              size_hint=(1, None), height=dp(30), halign="left"))

        def _wrap_touch(inst, touch, m=modal, c=card):
            if not c.collide_point(*touch.pos):
                m.dismiss()
                return True
            return False

        wrap.bind(on_touch_down=_wrap_touch)
        wrap.add_widget(card)
        modal.add_widget(wrap)
        card.opacity = 0
        modal.bind(on_open=lambda *a: Animation(opacity=1, d=0.15, t="out_quad").start(card))
        modal.bind(on_open=lambda *a, m=modal: self._modal_opened(m))
        modal.bind(on_dismiss=lambda *a, m=modal: self._modal_closed(m))
        return modal, card, wrap

    def on_pause(self):
        if self.phase == "browse":
            self.webview_ctl.pause()
        return True

    def on_resume(self):
        if self.phase == "browse":
            self.webview_ctl.resume()

    def on_stop(self):
        self.phase = "idle"
        try:
            if self.home_screen and self.home_screen.logo:
                self.home_screen.logo.stop_pulse()
        except Exception:
            pass
        try:
            if self.vpn_screen and self.vpn_screen.ring:
                self.vpn_screen.ring.stop_spin()
        except Exception:
            pass
        self._stop_stealth()
        for m in list(self._modals):
            try:
                m.dismiss()
            except Exception:
                pass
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
