"""LIMBO - proyector de gestos corporales y memoria.
Por defecto en pantalla horizontal (1920 x 1080). Para una pantalla vertical usa
--ancho 1080 --alto 1920.

Flujo (todas las transiciones son desvanecimientos):
  1. PORTADA   : el título "limbo" y la frase, en blanco, sobre negro. Nada más.
  2. CÁMARA    : al detectar a una persona aparece solo la cámara, a pantalla completa. La
                 frase queda al 50 % de opacidad y arriba una indicación. Se necesita una POSE
                 CLARA: cuerpo bien visible, quieto durante un momento y parecido a una foto
                 del archivo. Una barra roja (sin números) se llena mientras mantienes la pose.
  3. FOTO      : suena el obturador; tu imagen se recorta en VERTICAL (cuerpo entero), se hace
                 más pequeña y pasa a un costado, y la fotografía parecida (sin esqueleto,
                 solo con la sombra roja sobre la persona) ocupa toda la pantalla (3 s).
  4. RELATO    : la fotografía baja al 60 % de opacidad y aparece el texto en blanco: arriba
                 el título y la fuente, abajo el relato (20 s, sin barra).
  5. Vuelve la PORTADA, con el título en rojo.

Uso:  python pose_app_limbo.py [--camera 0] [--fullscreen] [--lite | --heavy]
                               [--ancho 1920 --alto 1080] [--girar derecha|izquierda]
                               [--rotar-camara derecha|izquierda] [--sin-sonido]
Teclas:  espacio = saltar de etapa | s = mostrar/ocultar el esqueleto
         f = pantalla completa | q o ESC = salir

Los textos de cada foto (título, descripción/relato y fuente) están en poses.json,
junto a la carpeta "poses". La tipografía es Consolas (viene con Windows). Si quieres otra,
copia el archivo a esta carpeta con el nombre  fuente.ttf  y se usará esa.
"""
import argparse
import os
import subprocess
import sys
import tempfile
import time
import wave
from collections import deque
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pose_common import (CONNECTIONS, JOINTS, L_SH, POSES_DIR, R_SH, VIS_MIN,
                         PoseAnalyzer, imread, load_db, load_meta, normalize,
                         pose_distances, usable)

# ======================== TEXTOS QUE PUEDES CAMBIAR ========================
TITULO = "limbo"
SUBTITULO = "un pueblo sin memoria es un pueblo sin futuro"
MSG_UBICATE = "ubícate frente a la cámara con hombros visibles y haz una pose de la lamina"

# ===================== LAS 3 POSES (GRUPOS DE FOTOS) =======================
# Cada pose es un grupo de varias fotos de la carpeta "poses". Escribe los nombres de las
# fotos (con o sin extensión: "1a.png" o "1a"). Solo esas fotos pueden ser elegidas, y todas
# las de un grupo muestran el mismo título, relato y fuente (los de aquí abajo).
# Si dejas una lista de fotos vacía, esa pose no se usa. Si dejas las TRES vacías, el programa
# funciona como antes: usa todas las fotos y los textos de poses.json.
# Si dejas un texto vacío ("") se usa el de esa foto en poses.json.
POSES_AGRUPADAS = {
    "pose_1_accion": {            # pictograma 1: acción (figura inclinada, caminando, manos al frente)
        "fotos": ['21a.png', '8a.png'],
        "titulo": "",                # vacío = cada foto usa su título de poses.json
        "relato": "",                # vacío = cada foto usa su relato de poses.json
        "fuente": "",
    },
    "pose_2_corriendo": {            # pictograma 2: figura corriendo
        "fotos": ['27a.png', '25a.png', '24a.png', '17a.png', '15a.png', '13a.png', '12a.png', '10a.png', '6a.png'],
        "titulo": "",
        "relato": "",
        "fuente": "",
    },
    "pose_3_manos_en_la_cabeza": {   # pictograma 3: de pie, manos detrás de la cabeza
        "fotos": ['2a.png', '23a.png', '1a.png', '20a.png', '14a.png', '4a.png', '5a.png', '9a.png'],
        "titulo": "",
        "relato": "",
        "fuente": "",
    },
}

# ================= COLORES: van en orden (azul, verde, rojo) ===============
ROJO = (0, 0, 191)                # el rojo de todo: esqueleto, barras, marcos, destello
BLANCO = (255, 255, 255)          # el color de los textos
COLOR_TITULO_INICIO = BLANCO      # título de la primera pantalla
COLOR_TITULO_REGRESO = ROJO       # título cuando se vuelve a la portada después de un relato
COLOR_TEXTOS = BLANCO
FONDO_BARRA = (0, 0, 60)          # carril oscuro de las barras

# ============================ TIEMPOS (segundos) ============================
FOTO_S = 3.0                      # la foto sola, con tu imagen al costado
RELATO_S = 25.0                   # lectura del relato
PRESENTE_S = 0.6                  # tiempo viendo a una persona antes de pasar a la cámara
SALE_S = 2.5                      # sin persona este tiempo en la cámara -> vuelve a la portada
PORTADA_MIN_S = 6.0               # la portada se ve al menos esto después de un relato

# ======================= POSE CLARA (ajustables) ==========================
HOLD_S = 1.5                      # tiempo que hay que mantener la pose clara
STEADY_S = 1.0                    # ventana para medir que estás quieto
STEADY_MAX = 0.12                 # movimiento máximo permitido (en anchos de hombros)
VIS_CLARA = 0.6                   # visibilidad mínima de hombros, codos y muñecas
MATCH_MAX = 0.55              # qué tan parecida debe ser a una foto (menor = más exigente)
PACIENCIA_S = 25.0                # tras este tiempo se acepta una pose menos parecida

# ======================= OPACIDADES Y DISEÑO ==============================
OPAC_SUBTITULO = 0.5              # frase mientras dura el proyecto
OPAC_FOTO_RELATO = 0.6            # fotografía mientras se lee el relato
MINI_ANCHO = 0.38                 # tamaño de tu imagen al costado, en pantalla vertical (fracción del ancho)
MINI_ALTO_HORIZ = 0.82            # en pantalla horizontal: alto de tu imagen (fracción del alto); sale en VERTICAL
MINI_ASPECTO = 9 / 16             # ancho/alto de tu imagen en pantalla horizontal (9/16 = bien vertical; 4/5 = más ancha)
RADIO_ESQUINAS = 0.07             # esquinas redondeadas de tu imagen (fracción del lado corto; 0 = rectas)
LLENAR_PANTALLA = False           # True = la cámara y la fotografía llenan toda la pantalla (se recorta lo que sobra); False = se ven completas, con franjas negras
RECORTE_AJUSTADO = False          # False = tu imagen usa TODA la altura de la cámara (se ve más de la pose); True = se acerca al cuerpo
MARGEN_CUERPO = 0.12              # aire alrededor del cuerpo al recortar tu imagen (fracción del alto del cuerpo)
MINI_LADO = "derecha"             # "derecha" o "izquierda"
MINI_ARRIBA = 0.03                # posición vertical de tu imagen (fracción del alto)
ESQUELETO_EN_FOTO = False          # dibujar el esqueleto sobre la fotografía del archivo (False = solo la sombra roja)
RESALTAR_PERSONA = True           # teñir de rojo translúcido a la persona de la foto que fue elegida
OPAC_RESALTE = 0.40               # opacidad de ese rojo (0 = nada, 1 = rojo sólido)
MANCHA_RELLENA = False            # True = rellena TODO el contorno del cuerpo (más como una silueta, menos preciso)
GROSOR_MANCHA = 2               # grosor de la mancha roja (1 = fina, 2 = bien gruesa)
CENTRAR_PERSONA = True            # la persona elegida queda en el centro de la pantalla
FONDO_TONO = 78                   # gris del fondo (0 = negro, 255 = blanco)
FONDO_MEZCLA = 0.45               # cuánto se parece el fondo a la foto (0 = gris liso, 1 = foto desenfocada)
MOSTRAR_COINCIDENCIA = False       # texto abajo: qué foto se eligió y qué tan parecida es
MOSTRAR_ARCHIVO = True            # incluir el nombre del archivo (ej. 12a.png) en ese texto
PARECIDO_CERO = 1.8               # distancia que equivale a 0 % de parecido (solo para el texto)
ATENUAR_RESTO = 0.0               # oscurece el resto de la foto (0 = no, 0.3 = un poco) para que la persona destaque
PERSONAS_A_DETECTAR = 1             # 1 = detecta solo a una persona (evita el esqueleto doble fantasma); 2 o 3 = varias
DIBUJAR_OTRAS_PERSONAS = False    # False = en la cámara solo se dibuja un esqueleto (el tuyo); True = también el de otras personas
BARRA_RELATO = False              # barra roja que baja mientras se lee el relato (False = sin barra)
DEBUG_POSE = False                 # imprime en la consola por qué la pose se acepta o no (pon False al terminar de ajustar)

ALPHA = 0.5                       # suavizado de la pose para comparar
DRAW_ALPHA = 0.35                 # suavizado del esqueleto dibujado
SWITCH_MARGIN = 0.03
SWITCH_FRAMES = 4
NO_REPETIR = 2                    # las últimas N fotos mostradas no vuelven a salir (0 = siempre la más parecida)
BORDE_SUAVE = 0.025               # difuminado hacia las franjas negras (0 = borde recto)


# ---------------------------------------------------------------------------
# Tipografía y texto
# ---------------------------------------------------------------------------
def ruta_fuente():
    candidatas = ["fuente.ttf", "fuente.otf", "consolas.ttf", "Consolas.ttf", "consola.ttf",
                  r"C:\Windows\Fonts\consola.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
                  "/System/Library/Fonts/Menlo.ttc"]
    for c in candidatas:
        if os.path.exists(c):
            return c
    return None


@lru_cache(maxsize=None)
def fuente(size):
    ruta = ruta_fuente()
    return ImageFont.truetype(ruta, size) if ruta else ImageFont.load_default()


def ancho_texto(font, s):
    if not s:
        return 0
    b = font.getbbox(s)
    return b[2] - b[0]


def partir(texto, font, ancho):
    """Parte el texto en líneas que caben en 'ancho' píxeles."""
    lineas = []
    for parrafo in str(texto).split("\n"):
        cur = ""
        for palabra in parrafo.split():
            prueba = (cur + " " + palabra).strip()
            if ancho_texto(font, prueba) <= ancho:
                cur = prueba
            else:
                if cur:
                    lineas.append(cur)
                cur = palabra
        lineas.append(cur)
    return lineas


class Capa:
    """Un texto ya dibujado (máscara + sombra suave) listo para mezclar con opacidad."""

    def __init__(self, lineas, size, ancho, x, y, alinear="centro", interl=1.45):
        font = fuente(size)
        lh = int(size * interl)
        pad = int(size * 0.3)
        extra = 0 if alinear == "centro" else pad          # margen para que no se corte la última letra
        img = Image.new("L", (ancho + 2 * extra, lh * len(lineas) + 2 * pad), 0)
        d = ImageDraw.Draw(img)
        for i, linea in enumerate(lineas):
            x0 = (ancho - ancho_texto(font, linea)) // 2 if alinear == "centro" else extra
            d.text((x0, pad + i * lh), linea, font=font, fill=255)
        x -= extra
        self.m = np.array(img)
        self.sombra = np.clip(cv2.GaussianBlur(self.m, (0, 0), max(2.0, size / 9)) * 1.7, 0, 255).astype(np.uint8)
        self.x, self.y = x, y
        self.h, self.w = self.m.shape

    def poner(self, canvas, color, alpha):
        if alpha < 0.004:
            return
        H, W = canvas.shape[:2]
        x0, y0 = max(self.x, 0), max(self.y, 0)
        x1, y1 = min(self.x + self.w, W), min(self.y + self.h, H)
        if x1 <= x0 or y1 <= y0:
            return
        sl = (slice(y0 - self.y, y1 - self.y), slice(x0 - self.x, x1 - self.x))
        roi = canvas[y0:y1, x0:x1].astype(np.float32)
        sh = (self.sombra[sl].astype(np.float32) * (alpha * 0.75 / 255.0))[..., None]
        mk = (self.m[sl].astype(np.float32) * (alpha / 255.0))[..., None]
        roi = roi * (1 - sh)
        roi = roi * (1 - mk) + np.array(color, np.float32) * mk
        canvas[y0:y1, x0:x1] = roi.astype(np.uint8)


# ---------------------------------------------------------------------------
# Sonido de obturador
# ---------------------------------------------------------------------------
def make_shutter_wav(path, sr=22050):
    rng = np.random.default_rng(7)
    n = int(sr * 0.24)
    out = np.zeros(n)

    def click(start, dur, tau, f0, gain):
        t = np.arange(int(sr * dur)) / sr
        noise = np.diff(rng.normal(0, 1, t.size), prepend=0.0)
        noise /= np.abs(noise).max() + 1e-9
        sig = (0.8 * noise * np.exp(-t / tau)
               + 0.6 * np.sin(2 * np.pi * f0 * t) * np.exp(-t / (tau * 0.7)))
        i = int(start * sr)
        out[i:i + sig.size] += gain * sig[:n - i]

    click(0.000, 0.060, 0.012, 1900, 1.0)
    click(0.085, 0.110, 0.022, 1100, 0.8)
    out = out / (np.abs(out).max() + 1e-9) * 0.85
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes((out * 32767).astype("<i2").tobytes())


def prepare_sound():
    """Devuelve la ruta del sonido: obturador.wav si existe, o uno generado."""
    if os.path.exists("obturador.wav"):
        return os.path.abspath("obturador.wav")
    path = os.path.join(tempfile.gettempdir(), "memoria_obturador.wav")
    try:
        make_shutter_wav(path)
        return path
    except Exception:
        return None


def play_sound(path):
    if not path:
        return
    try:
        if sys.platform.startswith("win"):
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            for cmd in ("afplay", "paplay", "aplay"):
                if subprocess.call(["which", cmd], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL) == 0:
                    subprocess.Popen([cmd, path], stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
                    break
    except Exception:
        pass


def open_camera(source):
    if str(source).isdigit():
        idx = int(source)
        if sys.platform.startswith("win"):
            return cv2.VideoCapture(idx, cv2.CAP_DSHOW)
        return cv2.VideoCapture(idx)
    return cv2.VideoCapture(source)


# ---------------------------------------------------------------------------
# Imágenes
# ---------------------------------------------------------------------------
def encajar(img, W, H):
    """Pone la imagen COMPLETA dentro de W x H, sin zoom ni recorte ni deformación.
    Lo que sobra queda negro. Devuelve (lienzo, escala, x0, y0)."""
    ih, iw = img.shape[:2]
    s = min(W / iw, H / ih)
    nw, nh = min(W, int(round(iw * s))), min(H, int(round(ih * s)))
    x0, y0 = (W - nw) // 2, (H - nh) // 2
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    # borde suave: solo en los lados que dan a una franja negra
    for eje, largo, hay_franja in ((1, nw, W - nw > 4), (0, nh, H - nh > 4)):
        n = int(largo * BORDE_SUAVE)
        if hay_franja and n > 1:
            f = np.ones(largo, np.float32)
            f[:n] = np.linspace(0, 1, n)
            f[-n:] = np.linspace(1, 0, n)
            forma = (1, largo, 1) if eje == 1 else (largo, 1, 1)
            r = (r * f.reshape(forma)).astype(np.uint8)
    lienzo = np.zeros((H, W, 3), np.uint8)
    lienzo[y0:y0 + nh, x0:x0 + nw] = r
    return lienzo, s, x0, y0


def camera_view(frame, w, h, cx=0.5):
    """La cámara en w x h. Con LLENAR_PANTALLA recorta lo que sobra (centrada en cx, fracción del
    ancho); si no, la muestra completa. Devuelve también cómo pasar de la cámara a la pantalla."""
    if not LLENAR_PANTALLA:
        view, s, x0, y0 = encajar(frame, w, h)
        return view, np.array([-x0 / s, -y0 / s], np.float32), np.array([s, s], np.float32)
    fh, fw = frame.shape[:2]
    if fw / fh > w / h:
        cw_src, ch_src = fh * w / h, float(fh)
    else:
        cw_src, ch_src = float(fw), fw * h / w
    x0 = min(max(cx * fw - cw_src / 2, 0), fw - cw_src)
    y0 = (fh - ch_src) / 2
    xi, yi = int(round(x0)), int(round(y0))
    crop = frame[yi:yi + int(ch_src), xi:xi + int(cw_src)]
    view = cv2.resize(crop, (w, h))
    return view, np.array([xi, yi], np.float32), np.array(
        [w / crop.shape[1], h / crop.shape[0]], np.float32)


def esqueleto(img, pts, vis, grosor, vmin=VIS_MIN, contorno=False):
    p = lambda j: (int(pts[j][0]), int(pts[j][1]))
    if contorno:                  # borde blanco para que el rojo se vea sobre cualquier foto
        for a, b in CONNECTIONS:
            if vis[a] >= vmin and vis[b] >= vmin:
                cv2.line(img, p(a), p(b), BLANCO, grosor + 4, cv2.LINE_AA)
        for j in JOINTS:
            if vis[j] >= vmin:
                cv2.circle(img, p(j), int(grosor * 1.6) + 2, BLANCO, -1, cv2.LINE_AA)
    for a, b in CONNECTIONS:
        if vis[a] >= vmin and vis[b] >= vmin:
            cv2.line(img, p(a), p(b), ROJO, grosor, cv2.LINE_AA)
    for j in JOINTS:
        if vis[j] >= vmin:
            cv2.circle(img, p(j), int(grosor * 1.6), ROJO, -1, cv2.LINE_AA)


def cubrir(img, W, H, cx=0.5, cy=0.5):
    """Llena W x H con la foto (recortando lo que sobre), centrada en (cx, cy) de la foto.
    Devuelve (lienzo, escala, x0, y0) para pasar puntos de la foto a la pantalla."""
    ih, iw = img.shape[:2]
    s = max(W / iw, H / ih)
    nw, nh = max(W, int(round(iw * s))), max(H, int(round(ih * s)))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    x0 = int(min(max(cx * nw - W / 2, 0), nw - W))
    y0 = int(min(max(cy * nh - H / 2, 0), nh - H))
    return r[y0:y0 + H, x0:x0 + W].copy(), nw / iw, -x0, -y0


@lru_cache(maxsize=16)
def mascara_redonda(w, h, r):
    """Máscara (0 a 1) de un rectángulo w x h con esquinas redondeadas de radio r."""
    r = max(0, min(r, min(w, h) // 2 - 1))
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1)
    cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1)
    for cx_, cy_ in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
        cv2.circle(m, (cx_, cy_), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255.0


def fondo_gris(base, W, H):
    """Fondo de W x H: gris mezclado con la propia foto muy desenfocada y sin color."""
    ih, iw = base.shape[:2]
    s = max(W / iw, H / ih)
    nw, nh = max(W, int(round(iw * s))), max(H, int(round(ih * s)))
    peq = cv2.resize(base, (max(2, nw // 10), max(2, nh // 10)), interpolation=cv2.INTER_AREA)
    peq = cv2.GaussianBlur(peq, (0, 0), 5)
    g = cv2.cvtColor(cv2.cvtColor(peq, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32)
    g = cv2.resize(g, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0, y0 = (nw - W) // 2, (nh - H) // 2
    g = g[y0:y0 + H, x0:x0 + W]
    return np.clip(g * FONDO_MEZCLA + FONDO_TONO * (1 - FONDO_MEZCLA), 0, 255).astype(np.uint8)


def foto_centrada(img, base, W, H, cx, cy):
    """La foto COMPLETA (sin deformar) con la persona elegida en el centro de la pantalla.
    Lo que queda vacío se rellena con el fondo gris. Devuelve (lienzo, escala, x0, y0)."""
    ih, iw = img.shape[:2]
    s = min(W / iw, H / ih)
    nw, nh = max(1, int(round(iw * s))), max(1, int(round(ih * s)))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    if CENTRAR_PERSONA:
        x0 = int(round(W / 2 - cx * nw))
        y0 = int(round(H / 2 - cy * nh))
    else:
        x0, y0 = (W - nw) // 2, (H - nh) // 2
    y0 = min(max(y0, min(0, H - nh)), max(0, H - nh))       # arriba y abajo no deja huecos
    lienzo = fondo_gris(base, W, H)
    a = np.ones((nh, nw), np.float32)                          # bordes suaves hacia el fondo
    n_x, n_y = int(nw * BORDE_SUAVE), int(nh * BORDE_SUAVE)
    if n_x > 1:
        if x0 > 4:
            a[:, :n_x] *= np.linspace(0, 1, n_x, dtype=np.float32)[None, :]
        if x0 + nw < W - 4:
            a[:, -n_x:] *= np.linspace(1, 0, n_x, dtype=np.float32)[None, :]
    if n_y > 1:
        if y0 > 4:
            a[:n_y] *= np.linspace(0, 1, n_y, dtype=np.float32)[:, None]
        if y0 + nh < H - 4:
            a[-n_y:] *= np.linspace(1, 0, n_y, dtype=np.float32)[:, None]
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + nw, W), min(y0 + nh, H)
    if X1 > X0 and Y1 > Y0:
        sub = r[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
        al = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None]
        roi = lienzo[Y0:Y1, X0:X1].astype(np.float32)
        lienzo[Y0:Y1, X0:X1] = (roi * (1 - al) + sub * al).astype(np.uint8)
    return lienzo, s, x0, y0


def oscurecer_bordes(img):
    """Oscurece arriba y abajo para que el texto blanco se lea mejor."""
    H = img.shape[0]
    y = np.linspace(0, 1, H, dtype=np.float32)
    f = 1 - np.clip(1 - y / 0.22, 0, 1) * 0.55 - np.clip((y - 0.50) / 0.50, 0, 1) * 0.60
    return (img.astype(np.float32) * f[:, None, None]).astype(np.uint8)


def resaltar_persona(img, pts, vis, opac=OPAC_RESALTE, atenuar=ATENUAR_RESTO, g=GROSOR_MANCHA):
    """Tiñe de rojo translúcido a la persona elegida. pts: puntos en píxeles de 'img'.
    La silueta se aproxima con sus puntos (torso, brazos, piernas y cabeza)."""
    h, w = img.shape[:2]
    ok = lambda j: vis[j] >= VIS_MIN
    P = lambda j: (int(round(pts[j][0])), int(round(pts[j][1])))
    sw = max(float(np.linalg.norm(pts[L_SH] - pts[R_SH])), 8.0)      # ancho de hombros
    m = np.zeros((h, w), np.uint8)
    if ok(11) and ok(12):                                            # torso
        if ok(23) and ok(24):
            cuadro = [P(11), P(12), P(24), P(23)]
        else:                                                        # caderas fuera de foto
            baja = np.array([0, 1.3 * sw])
            cuadro = [P(11), P(12), tuple(np.round(pts[12] + baja).astype(int)),
                      tuple(np.round(pts[11] + baja).astype(int))]
        cv2.fillPoly(m, [np.array(cuadro, np.int32)], 255)
    for a, b, k in ((11, 13, 0.38), (13, 15, 0.34), (12, 14, 0.38), (14, 16, 0.34),
                    (23, 25, 0.50), (25, 27, 0.42), (24, 26, 0.50), (26, 28, 0.42)):
        if ok(a) and ok(b):
            cv2.line(m, P(a), P(b), 255, max(2, int(k * g * sw)), cv2.LINE_AA)
            cv2.circle(m, P(b), max(1, int(k * g * sw / 2)), 255, -1, cv2.LINE_AA)
    for j in (15, 16):                                               # manos
        if ok(j):
            cv2.circle(m, P(j), max(2, int(0.22 * g * sw)), 255, -1, cv2.LINE_AA)
    if ok(0):                                                        # cabeza
        c = (int(round(pts[0][0])), int(round(pts[0][1] - 0.12 * sw)))
        cv2.circle(m, c, max(3, int(0.60 * sw)), 255, -1, cv2.LINE_AA)      # la cabeza no crece con el grosor
    for j in (27, 28):                                               # pies
        if ok(j):
            cv2.circle(m, P(j), max(2, int(0.25 * g * sw)), 255, -1, cv2.LINE_AA)
    if ok(0) and ok(11) and ok(12):                                  # cuello
        cab = (pts[0][0], pts[0][1] - 0.12 * sw)
        mid = (pts[11] + pts[12]) / 2
        cv2.line(m, (int(round(cab[0])), int(round(cab[1]))), (int(round(mid[0])), int(round(mid[1]))),
                 255, max(2, int(0.5 * g * sw)), cv2.LINE_AA)
    if MANCHA_RELLENA:
        conj = np.array([P(j) for j in JOINTS if ok(j)], np.int32)
        if len(conj) >= 3:
            cv2.fillConvexPoly(m, cv2.convexHull(conj), 255)
    if not m.any():
        return img
    m = cv2.GaussianBlur(m, (0, 0), max(2.0, sw * 0.07)).astype(np.float32) / 255.0
    out = img.astype(np.float32)
    if atenuar > 0:
        out *= (1 - atenuar * (1 - m))[..., None]
    a = (m * opac)[..., None]
    out = out * (1 - a) + np.array(ROJO, np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# Grupos de fotos (las 3 poses)
# ---------------------------------------------------------------------------
def _clave(nombre):
    return os.path.splitext(str(nombre))[0].strip().lower()


_GRUPO = {_clave(f): g for g, cfg in POSES_AGRUPADAS.items() for f in cfg.get("fotos", [])}


def grupo_de(nombre):
    """Nombre de la pose a la que pertenece una foto (o None)."""
    return _GRUPO.get(_clave(nombre))


def info_foto(meta, nombre):
    """Título, relato y fuente de una foto: los de su pose si los escribiste arriba."""
    info = dict(meta.get(nombre, {}))
    g = grupo_de(nombre)
    if g:
        for k in ("titulo", "relato", "fuente"):
            if POSES_AGRUPADAS[g].get(k):
                info[k] = POSES_AGRUPADAS[g][k]
                if k == "relato":
                    info.pop("descripcion", None)
    return info


def preparar_grupos(db):
    """Limita las fotos elegibles a las de las 3 poses (si hay alguna escrita)."""
    if not _GRUPO:
        return db
    files = [str(f) for f in db["files"]]
    perm = np.array([_clave(f) in _GRUPO for f in files], bool)
    hay = {_clave(f) for f in files}
    for k in _GRUPO:
        if k not in hay:
            print(f"AVISO: la foto '{k}' no está en pose_descriptors.npz "
                  "(¿está bien escrita o falta correr pose_enroll.py?)")
    for g in POSES_AGRUPADAS:
        n = sum(1 for f, p in zip(files, perm) if p and _GRUPO[_clave(f)] == g)
        print(f"{g}: {n} persona(s) en fotos de este grupo")
    if not perm.any():
        raise SystemExit("Ninguna de las fotos de POSES_AGRUPADAS está en la base de datos.")
    db = dict(db)
    db["permitidas"] = perm
    return db


# ---------------------------------------------------------------------------
# Datos y estado
# ---------------------------------------------------------------------------
class Photos:
    def __init__(self):
        self.imgs = {}

    def get(self, name):
        if name not in self.imgs:
            img = imread(os.path.join(POSES_DIR, name))
            self.imgs[name] = img if img is not None else np.zeros((400, 400, 3), np.uint8)
        return self.imgs[name]


class Estado:
    """Pose suavizada y foto candidata."""

    def __init__(self):
        self.reset_pose()
        self.recientes = deque(maxlen=max(NO_REPETIR, 0))   # últimas fotos mostradas

    def reset_pose(self):
        self.smooth = self.svis = None
        self.cur = self.cand = None
        self.cand_n = 0
        self.dist = None
        self.ultimas_d = None
        self.cam_start = None
        self.last_cur, self.cur_since = None, 0.0


def update_match(st, xy, vis, db):
    q = normalize(xy)
    if st.smooth is None:
        st.smooth, st.svis = q, vis.copy()
    else:
        st.smooth = ALPHA * q + (1 - ALPHA) * st.smooth
        st.svis = ALPHA * vis + (1 - ALPHA) * st.svis
    d = pose_distances(st.smooth, st.svis, db["norm"], db["vis"])
    if "permitidas" in db:
        d[~db["permitidas"]] = np.inf
    # no repetir las últimas fotos, siempre que quede al menos una para elegir
    for nombre in reversed(st.recientes):
        resto = np.where(db["files"] == nombre, np.inf, d)
        if np.isfinite(resto).any():
            d = resto
    best = int(np.argmin(d))
    if not np.isfinite(d[best]):
        st.dist, st.cur = None, None
        return
    if st.cur is None or not np.isfinite(d[st.cur]):
        st.cur, st.cand, st.cand_n = best, None, 0
    elif best != st.cur and d[best] < d[st.cur] - SWITCH_MARGIN:
        st.cand_n = st.cand_n + 1 if st.cand == best else 1
        st.cand = best
        if st.cand_n >= SWITCH_FRAMES:
            st.cur, st.cand, st.cand_n = best, None, 0
    else:
        st.cand, st.cand_n = None, 0
    st.dist = float(d[st.cur])
    st.ultimas_d = d


class Animacion:
    """Cada elemento se acerca suavemente a su valor objetivo: así todo es un desvanecimiento."""
    TAU = {"G": 0.40}

    def __init__(self):
        self.v = {k: 0.0 for k in ("title", "sub_c", "sub_b", "msg", "cam", "photo", "txt", "bar", "G", "info")}

    def update(self, dt, objetivo):
        for k, t in objetivo.items():
            tau = self.TAU.get(k, 0.30)
            self.v[k] += (t - self.v[k]) * (1 - np.exp(-dt / tau))
            if abs(t - self.v[k]) < 0.004:
                self.v[k] = t


class Sesion:
    def __init__(self, db, meta, photos, W=1080, H=1920, sound_path=None, play=play_sound):
        self.db, self.meta, self.photos = db, meta, photos
        self.W, self.H = W, H
        self.s = min(W, H) / 1080.0        # escala de los textos (sirve para horizontal y vertical)
        self.sound_path, self.play = sound_path, play
        self.state = Estado()
        self.anim = Animacion()
        self.phase, self.phase_start = "portada", 0.0
        self.ciclos = 0
        self.titulo_color = COLOR_TITULO_INICIO
        self.portada_desde = -1e9
        self.presente_desde = None
        self.ultima_vez = -1e9
        self.show_skel = True
        self.draw_pts = None
        self.live = self.snapshot = None
        self.draw_vis = None
        self.cx = 0.5                          # dónde está la persona (fracción del ancho de la cámara)
        self.cam_rect = (0, 0, W, H)           # dónde queda la cámara dentro de la pantalla
        self.cam_off = np.zeros(2, np.float32)
        self.cam_sc = np.ones(2, np.float32)
        self.snap_rect = None                  # recorte vertical de tu imagen (x, y, ancho, alto)
        self.locked = None
        self.hist = deque()
        self.hold = 0.0
        self.flash = 0.0
        self.t_ant = None
        self.cache = {}
        self.capa_info = None
        self._capas_fijas()

    # ---- textos fijos
    def _capas_fijas(self):
        W, H, s = self.W, self.H, self.s
        ft = int(260 * s)
        self.capa_titulo = Capa([TITULO], ft, W, 0, int(H * 0.36), interl=1.2)
        fs = int(44 * s)
        lin = partir(SUBTITULO, fuente(fs), int(W * 0.80))
        self.capa_sub_c = Capa(lin, fs, W, 0, int(H * 0.36) + self.capa_titulo.h + int(10 * s))
        fb = int(30 * s)
        lin = partir(SUBTITULO, fuente(fb), int(W * 0.86))
        c = Capa(lin, fb, W, 0, 0)
        c.y = H - int(70 * s) - c.h
        self.capa_sub_b = c
        fm = int(36 * s)
        self.capa_msg = Capa(partir(MSG_UBICATE, fuente(fm), int(W * 0.86)), fm, W, 0, int(60 * s))
        self.horiz = W > H
        self.margen = int(0.04 * W)
        # tu imagen: en pantalla vertical sigue la proporción de la pantalla; en horizontal es VERTICAL
        if self.horiz:
            self.mini_h = int(H * MINI_ALTO_HORIZ)
            self.mini_w = int(self.mini_h * MINI_ASPECTO)
        else:
            self.mini_w = int(W * MINI_ANCHO)
            self.mini_h = int(self.mini_w * H / W)
        self.mini_y = self.margen if self.horiz else int(H * MINI_ARRIBA)
        self.solido_rojo = np.full((H, W, 3), ROJO, np.uint8)

    # ---- recorte vertical del cuerpo
    def recorte_cuerpo(self):
        """Rectángulo vertical (x, y, ancho, alto), en coordenadas de pantalla, que encuadra el cuerpo entero."""
        asp = self.mini_w / self.mini_h
        x0, y0, nw, nh = self.cam_rect
        xmin = xmax = x0 + nw / 2                  # si no hay cuerpo: centrado en la cámara
        ymin, ymax = float(y0), float(y0 + nh)
        if self.draw_pts is not None and self.draw_vis is not None:
            P = (self.draw_pts - self.cam_off) * self.cam_sc
            ok = self.draw_vis >= VIS_MIN
            if ok.sum() >= 4:
                xs, ys = P[ok, 0], P[ok, 1]
                xmin, xmax, ymin, ymax = xs.min(), xs.max(), ys.min(), ys.max()
                ymin -= 0.12 * max(ymax - ymin, 1.0)   # la cabeza llega más arriba que la nariz
                m = MARGEN_CUERPO * (ymax - ymin)
                xmin, xmax, ymin, ymax = xmin - m, xmax + m, ymin - m, ymax + m
        ch = max(ymax - ymin, (xmax - xmin) / asp)
        cw = ch * asp
        if not RECORTE_AJUSTADO:                    # toda la altura de la cámara, centrada en tu cuerpo
            ch = float(nh)
            cw = ch * asp
        k = min(1.0, nw / cw, nh / ch)              # nunca más grande que la cámara
        cw, ch = cw * k, ch * k
        cx = min(max((xmin + xmax) / 2, x0 + cw / 2), x0 + nw - cw / 2)
        cy = min(max((ymin + ymax) / 2, y0 + ch / 2), y0 + nh - ch / 2)
        return (cx - cw / 2, cy - ch / 2, cw, ch)

    def crear_info(self, nombre, dist):
        """Texto abajo: qué foto se eligió y qué tan parecida es a tu pose."""
        W, s = self.W, self.s
        partes = ["la persona marcada en rojo hace una pose parecida a la tuya"]
        if dist is not None and np.isfinite(dist):
            partes[0] += f" ({int(round(100 * max(0.0, 1 - dist / PARECIDO_CERO)))} %)"
        if MOSTRAR_ARCHIVO:
            partes.append("foto: " + nombre)
        pad = int(64 * s)
        ancho = W - 2 * pad
        if self.horiz:
            ancho -= self.margen + self.mini_w + int(48 * s)
        fs = int(26 * s)
        lin = partir("  ·  ".join(partes), fuente(fs), ancho)
        capa = Capa(lin, fs, ancho, pad, 0, alinear="izq")
        capa.y = self.capa_sub_b.y - capa.h - int(10 * s)
        return capa

    # ---- por foto
    def preparar_foto(self, idx):
        if ("foto", idx) in self.cache:
            return
        db = self.db
        name = str(db["files"][idx])
        img = self.photos.get(name).copy()
        ih, iw = img.shape[:2]
        pts = db["raw"][idx]
        vis = db["vis"][idx]
        puntos = pts * np.array([iw, ih], np.float32)
        base = img.copy()                                      # sin la mancha roja (para el fondo)
        if RESALTAR_PERSONA:
            img = resaltar_persona(img, puntos, vis)
        vis_ok = vis >= VIS_MIN                                # centro de la persona elegida
        if vis_ok.any():
            cx = float((pts[vis_ok, 0].min() + pts[vis_ok, 0].max()) / 2)
            cy = float((pts[vis_ok, 1].min() + pts[vis_ok, 1].max()) / 2)
        else:
            cx = cy = 0.5
        if LLENAR_PANTALLA:                                    # llena la pantalla, centrada en la persona elegida
            plano, esc, x0, y0 = cubrir(img, self.W, self.H, cx, cy)
        else:
            plano, esc, x0, y0 = foto_centrada(img, base, self.W, self.H, cx, cy)
        if ESQUELETO_EN_FOTO:
            en_pantalla = puntos * esc + np.array([x0, y0], np.float32)
            esqueleto(plano, en_pantalla, vis, max(4, int(self.W / 320)), contorno=True)
        self.cache[("foto", idx)] = (plano, oscurecer_bordes(plano))
        self.cache[("textos", idx)] = self._textos_foto(name)

    def _textos_foto(self, name):
        W, H, s = self.W, self.H, self.s
        info = info_foto(self.meta, name)
        pad = int(64 * s)
        ancho = W - 2 * pad
        x0 = pad
        ancho_arriba, x_arriba = ancho, pad
        if self.horiz:                                   # título al lado de tu imagen; el relato usa todo el ancho
            hueco = self.margen + self.mini_w + int(48 * s)
            ancho_arriba = W - hueco - 2 * pad
            if MINI_LADO != "derecha":
                x_arriba = pad + hueco
        titulo = info.get("titulo") or os.path.splitext(name)[0]
        lin = partir(titulo, fuente(int(40 * s)), ancho_arriba)[:2]
        if info.get("fuente"):
            lin_f = partir("Fuente: " + info["fuente"], fuente(int(28 * s)), ancho_arriba)[:3]
        else:
            lin_f = []
        arriba = [Capa(lin, int(40 * s), ancho_arriba, x_arriba, int(70 * s), alinear="izq")]
        if lin_f:
            arriba.append(Capa(lin_f, int(28 * s), ancho_arriba, x_arriba, int(70 * s) + arriba[0].h, alinear="izq"))
        # relato: abajo, a lo largo; el tamaño baja si es largo
        texto = info.get("relato") or info.get("descripcion") or "(Falta el relato de esta foto)"
        if self.horiz:                                   # el relato va en la columna del título, al lado de tu imagen
            ancho, x0 = ancho_arriba, x_arriba
            y_max = arriba[-1].y + arriba[-1].h + int(40 * s)
        else:
            y_max = self.mini_y + self.mini_h + int(40 * s)   # no pasa por encima de tu imagen
        y_fin = H - int(270 * s)
        alto_max = y_fin - y_max
        for size in range(int(40 * s), int(26 * s) - 1, -2):
            font = fuente(size)
            lines = partir(texto, font, ancho)
            if len(lines) * int(size * 1.45) + int(size * 0.6) <= alto_max:
                break
        else:
            n = max(1, (alto_max - int(size * 0.6)) // int(size * 1.45))
            lines = lines[:n]
            ult = lines[-1]
            while ult and ancho_texto(font, ult + "…") > ancho:
                ult = ult.rsplit(" ", 1)[0] if " " in ult else ult[:-1]
            lines[-1] = ult.rstrip(" ,;:.") + "…"
        capa = Capa(lines, size, ancho, x0, 0, alinear="izq")
        capa.y = y_fin - capa.h
        return arriba + [capa]


# ---------------------------------------------------------------------------
# Flujo
# ---------------------------------------------------------------------------
def objetivos(ss):
    T = dict(title=0, sub_c=0, sub_b=0, msg=0, cam=0, photo=0, txt=0, bar=0, G=0, info=0)
    ph = ss.phase
    if ph == "portada":
        T.update(title=1, sub_c=1)
        if ss.snapshot is not None:          # se desvanece sin cambiar de tamaño
            T["G"] = 1
    elif ph == "scan":
        T.update(sub_b=OPAC_SUBTITULO, msg=1, cam=1, bar=1)
    elif ph == "foto":
        T.update(sub_b=OPAC_SUBTITULO, cam=1, photo=1.0, G=1, info=1)
    elif ph == "relato":
        T.update(sub_b=OPAC_SUBTITULO, cam=1, photo=OPAC_FOTO_RELATO, txt=1, G=1, info=1,
                 bar=1 if BARRA_RELATO else 0)
    return T


def ir(ss, fase, now):
    ss.phase, ss.phase_start = fase, now
    if fase == "portada":
        ss.state.reset_pose()
        ss.hold = 0.0
        ss.hist.clear()
        ss.presente_desde = None
        ss.portada_desde = now
        ss.titulo_color = COLOR_TITULO_REGRESO if ss.ciclos > 0 else COLOR_TITULO_INICIO
    elif fase == "scan":
        ss.state.reset_pose()
        ss.hold = 0.0
        ss.hist.clear()


def imprimir_ranking(ss, idx):
    """Muestra en la ventana negra (consola) las fotos más parecidas y la elegida."""
    d = ss.state.ultimas_d
    if d is None:
        return
    print("\nFotos más parecidas (menor distancia = más parecida):")
    for i in [i for i in np.argsort(d) if np.isfinite(d[i])][:5]:
        marca = "  <-- elegida" if i == idx else ""
        print(f"   {ss.db['files'][i]}: {d[i]:.3f}{marca}")


def lock(ss, idx, now):
    d = ss.state.ultimas_d
    if d is not None and np.isfinite(d).any():
        idx = int(np.argmin(d))                 # siempre la foto MÁS parecida del momento
    ss.locked = idx
    dist = float(d[idx]) if d is not None and np.isfinite(d[idx]) else None
    ss.capa_info = ss.crear_info(str(ss.db["files"][idx]), dist) if MOSTRAR_COINCIDENCIA else None
    imprimir_ranking(ss, idx)
    ss.state.recientes.append(str(ss.db["files"][idx]))
    ss.preparar_foto(idx)
    ss.snapshot = ss.live.copy() if ss.live is not None else np.zeros((ss.H, ss.W, 3), np.uint8)
    ss.snap_rect = ss.recorte_cuerpo()          # tu imagen queda en vertical, con el cuerpo entero
    ss.flash = 1.0
    ss.play(ss.sound_path)
    ir(ss, "foto", now)


def skip(ss, now):
    if ss.phase == "scan":
        if ss.state.cur is not None:
            lock(ss, ss.state.cur, now)
    elif ss.phase == "foto":
        ir(ss, "relato", now)
    elif ss.phase == "relato":
        ss.ciclos += 1
        ir(ss, "portada", now)


def pose_clara(ss, main, now, limite):
    """¿Es una pose clara? Cuerpo visible, quieto y parecido a una foto del archivo."""
    st = ss.state
    pts, vis = main
    nucleo = [0, 11, 12, 13, 14, 15, 16]
    ancho = max(float(np.linalg.norm(pts[L_SH] - pts[R_SH])), 1e-6)
    centro = ((pts[L_SH] + pts[R_SH]) / 2) / ancho        # dónde está el cuerpo, en anchos de hombros
    ss.hist.append((now, normalize(pts)[nucleo], centro))
    while ss.hist and now - ss.hist[0][0] > STEADY_S:
        ss.hist.popleft()
    if now - ss.hist[0][0] < 0.7 * STEADY_S:
        return False                                       # aún falta ver un rato
    arr = np.stack([h[1] for h in ss.hist])
    mov_pose = float(np.linalg.norm(arr - arr.mean(0), axis=2).mean())      # cambia la forma de la pose
    cen = np.stack([h[2] for h in ss.hist])
    mov_cuerpo = float(np.linalg.norm(cen - cen.mean(0), axis=1).mean())    # camina o se desplaza
    movimiento = max(mov_pose, mov_cuerpo)
    visible = min(vis[11], vis[12]) >= VIS_CLARA and float(np.mean(vis[[13, 14, 15, 16]])) >= VIS_CLARA
    parecida = st.dist is not None and st.dist <= limite
    constante = st.cur is not None and now - st.cur_since >= 0.8
    if DEBUG_POSE:
        print(f"vis={min(vis[11], vis[12]):.2f}/{float(np.mean(vis[[13, 14, 15, 16]])):.2f} "
              f"mov={movimiento:.3f} dist={st.dist if st.dist is None else round(st.dist, 3)} "
              f"const={constante}")
    return bool(visible and movimiento <= STEADY_MAX and parecida and constante)


def avanzar(ss, now, dt, main):
    st = ss.state
    if main is not None:
        ss.ultima_vez = now

    if ss.phase == "portada":
        if ss.snapshot is not None and ss.anim.v["cam"] < 0.01 and ss.anim.v["photo"] < 0.01:
            ss.snapshot, ss.locked, ss.snap_rect = None, None, None   # ya se desvaneció
            ss.anim.v["G"] = 0.0
        if main is not None and now - ss.portada_desde >= PORTADA_MIN_S:
            if ss.presente_desde is None:
                ss.presente_desde = now
            if now - ss.presente_desde >= PRESENTE_S:
                ir(ss, "scan", now)
        else:
            ss.presente_desde = None

    elif ss.phase == "scan":
        if main is None:
            ss.hold = max(0.0, ss.hold - 2 * dt)
            if now - ss.ultima_vez > SALE_S:
                ir(ss, "portada", now)
            return
        update_match(st, main[0], main[1], ss.db)
        if st.cam_start is None:
            st.cam_start = now
        if st.cur != st.last_cur:
            st.last_cur, st.cur_since = st.cur, now
        limite = MATCH_MAX if now - st.cam_start < PACIENCIA_S else float("inf")
        if pose_clara(ss, main, now, limite):
            ss.hold += dt
        else:
            ss.hold = max(0.0, ss.hold - 2 * dt)
        if st.cur is not None and ss.hold >= HOLD_S:
            lock(ss, st.cur, now)

    elif ss.phase == "foto":
        if now - ss.phase_start >= FOTO_S:
            ir(ss, "relato", now)
    elif ss.phase == "relato":
        if now - ss.phase_start >= RELATO_S:
            ss.ciclos += 1
            ir(ss, "portada", now)


def ancho_hombros(p):
    return float(np.linalg.norm(p[0][L_SH] - p[0][R_SH]))


def vista_recortada(src, rect, g, w, h, mini_w):
    """Mientras tu imagen se encoge, el encuadre pasa de la cámara completa al recorte vertical
    del cuerpo, sin deformarla. g va de 0 a 1; (w, h) es el tamaño actual en pantalla."""
    H, W = src.shape[:2]
    rx, ry, rw, rh = rect
    k = rw / mini_w                                # píxeles de cámara por píxel de la miniatura
    kk = min(1 + g * (k - 1), W / w, H / h)         # el encuadre nunca se sale de la imagen
    cw, ch = w * kk, h * kk
    cx = (1 - g) * (W / 2) + g * (rx + rw / 2)
    cy = (1 - g) * (H / 2) + g * (ry + rh / 2)
    xa = int(round(min(max(cx - cw / 2, 0), W - cw)))
    ya = int(round(min(max(cy - ch / 2, 0), H - ch)))
    sub = src[ya:ya + int(round(ch)), xa:xa + int(round(cw))]
    if sub.size == 0:
        sub = src
    inter = cv2.INTER_AREA if kk >= 1 else cv2.INTER_LINEAR
    return cv2.resize(sub, (w, h), interpolation=inter)


def barra(canvas, frac, alpha, s):
    if alpha < 0.004:
        return
    H, W = canvas.shape[:2]
    th = max(6, int(9 * s))
    roi = canvas[H - th:H]
    ov = roi.copy()
    cv2.rectangle(ov, (0, 0), (W, th), FONDO_BARRA, -1)
    cv2.rectangle(ov, (0, 0), (int(W * max(0.0, min(1.0, frac))), th), ROJO, -1)
    cv2.addWeighted(ov, alpha, roi, 1 - alpha, 0, roi)


def componer(ss, now):
    W, H, s = ss.W, ss.H, ss.s
    A = ss.anim.v
    canvas = np.zeros((H, W, 3), np.uint8)

    # ---- fotografía del archivo (a pantalla completa)
    if ss.locked is not None and A["photo"] > 0.004:
        plano, oscuro = ss.cache[("foto", ss.locked)]
        t = A["txt"]
        img = plano if t < 0.01 else cv2.addWeighted(plano, 1 - t, oscuro, t, 0)
        canvas = cv2.convertScaleAbs(img, alpha=A["photo"])

    # ---- cámara en vivo o tu imagen congelada (que se encoge hacia un costado)
    if A["cam"] > 0.004:
        src = ss.snapshot if ss.snapshot is not None else ss.live
        if src is not None:
            g = A["G"] * A["G"] * (3 - 2 * A["G"])
            w = int(round(W - g * (W - ss.mini_w)))
            h = int(round(H - g * (H - ss.mini_h)))
            x = int(round(g * (W - ss.mini_w - ss.margen))) if MINI_LADO == "derecha" else int(round(g * ss.margen))
            y = int(round(g * ss.mini_y))
            if g < 0.001:
                img = src
            elif ss.snapshot is not None and ss.snap_rect is not None:
                img = vista_recortada(src, ss.snap_rect, g, w, h, ss.mini_w)
            else:
                img = cv2.resize(src, (w, h), interpolation=cv2.INTER_AREA)
            roi = canvas[y:y + h, x:x + w]
            img = img[:roi.shape[0], :roi.shape[1]]
            r = int(g * RADIO_ESQUINAS * min(w, h))
            if r >= 2:                                  # tu imagen con esquinas redondeadas
                a = (mascara_redonda(img.shape[1], img.shape[0], r) * A["cam"])[..., None]
                roi[:] = (roi * (1 - a) + img * a).astype(np.uint8)
            else:
                cv2.addWeighted(img, A["cam"], roi, 1 - A["cam"], 0, roi)

    # ---- sombras suaves para que los textos blancos se lean sobre la cámara
    if A["msg"] > 0.004:
        n = int(0.16 * H)
        f = 1 - np.linspace(0.55, 0, n, dtype=np.float32) * A["msg"]
        canvas[:n] = (canvas[:n].astype(np.float32) * f[:, None, None]).astype(np.uint8)
    if A["sub_b"] > 0.004 and ss.phase == "scan":
        n = int(0.14 * H)
        f = 1 - np.linspace(0, 0.50, n, dtype=np.float32) * A["sub_b"]
        canvas[H - n:] = (canvas[H - n:].astype(np.float32) * f[:, None, None]).astype(np.uint8)

    # ---- textos
    ss.capa_titulo.poner(canvas, ss.titulo_color, A["title"])
    ss.capa_sub_c.poner(canvas, COLOR_TEXTOS, A["sub_c"])
    ss.capa_sub_b.poner(canvas, COLOR_TEXTOS, A["sub_b"])
    ss.capa_msg.poner(canvas, COLOR_TEXTOS, A["msg"])
    if ss.capa_info is not None and A["info"] > 0.004:
        ss.capa_info.poner(canvas, COLOR_TEXTOS, A["info"] * 0.85)
    if ss.locked is not None and A["txt"] > 0.004:
        for capa in ss.cache[("textos", ss.locked)]:
            capa.poner(canvas, COLOR_TEXTOS, A["txt"])

    # ---- barras (sin números)
    if ss.phase == "scan":
        barra(canvas, ss.hold / HOLD_S, A["bar"], s)
    else:
        barra(canvas, 1 - (now - ss.phase_start) / RELATO_S if ss.phase == "relato" and BARRA_RELATO else 0.0,
              A["bar"] if BARRA_RELATO or ss.phase != "relato" else 0.0, s)

    # ---- destello rojo al sacar la foto
    if ss.flash > 0.01:
        a = 0.55 * ss.flash
        cv2.addWeighted(canvas, 1 - a, ss.solido_rojo, a, 0, canvas)
    return canvas


def process(frame_bgr, analyzer, ss, now=None):
    """Procesa un fotograma de la cámara y devuelve la pantalla completa."""
    now = time.time() if now is None else now
    dt = 0.033 if ss.t_ant is None else min(0.25, max(0.0, now - ss.t_ant))
    ss.t_ant = now
    W, H = ss.W, ss.H

    frame = cv2.flip(frame_bgr, 1)             # espejo
    people = [p for p in analyzer.detect(frame) if usable(*p)]
    main = max(people, key=ancho_hombros) if people else None

    ss.draw_vis = main[1] if main is not None else None
    if main is not None:
        prev = ss.draw_pts
        if prev is None or np.linalg.norm(main[0][L_SH] - prev[L_SH]) > ancho_hombros(main):
            ss.draw_pts = main[0].copy()
        else:
            ss.draw_pts = DRAW_ALPHA * main[0] + (1 - DRAW_ALPHA) * prev
    else:
        ss.draw_pts = None

    if ss.phase in ("portada", "scan"):
        if main is not None:
            ss.cx = 0.8 * ss.cx + 0.2 * float((main[0][L_SH][0] + main[0][R_SH][0]) / 2 / frame.shape[1])
        live, off, sc = camera_view(frame, W, H, ss.cx)
        ss.cam_off, ss.cam_sc = off, sc
        fh, fw = frame.shape[:2]
        nw, nh = min(W, int(round(fw * sc[0]))), min(H, int(round(fh * sc[0])))
        ss.cam_rect = ((W - nw) // 2, (H - nh) // 2, nw, nh)
        if ss.show_skel:
            for p in people:
                if p is main:
                    esqueleto(live, (ss.draw_pts - off) * sc, p[1], max(4, int(W / 170)))
                elif DIBUJAR_OTRAS_PERSONAS:
                    esqueleto(live, (p[0] - off) * sc, p[1], max(2, int(W / 300)))
        ss.live = live

    avanzar(ss, now, dt, main)
    ss.flash *= float(np.exp(-dt / 0.25))
    ss.anim.update(dt, objetivos(ss))
    return componer(ss, now)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", default="0",
                    help="número de cámara (0, 1, 2…) o URL, ej: http://IP:4747/video")
    ap.add_argument("--fullscreen", action="store_true")
    ap.add_argument("--lite", action="store_true", help="modelo más liviano, para computadores lentos")
    ap.add_argument("--heavy", action="store_true", help="modelo más preciso y más lento")
    ap.add_argument("--ancho", type=int, default=1920, help="ancho de la pantalla (por defecto 1920)")
    ap.add_argument("--alto", type=int, default=1080, help="alto de la pantalla (por defecto 1080)")
    ap.add_argument("--sin-sonido", action="store_true")
    ap.add_argument("--girar", choices=["no", "derecha", "izquierda"], default="no",
                    help="gira toda la imagen 90 grados (monitor girado que Windows muestra de lado)")
    ap.add_argument("--rotar-camara", choices=["no", "derecha", "izquierda"], default="no",
                    help="gira la imagen de la cámara 90 grados (cámara montada de lado)")
    args = ap.parse_args()

    db = preparar_grupos(load_db())
    meta = load_meta()
    print("Tipografía:", ruta_fuente() or "(la de Python, no se encontró Consolas)")
    kind = "heavy" if args.heavy else "lite" if args.lite else "full"
    analyzer = PoseAnalyzer(video=True, num_poses=PERSONAS_A_DETECTAR, kind=kind)
    cap = open_camera(args.camera)
    if not cap.isOpened():
        raise SystemExit(f"No se pudo abrir la cámara '{args.camera}'. "
                         "Ejecuta 'python camaras.py' para ver cuáles funcionan.")

    if str(args.camera).isdigit():      # pedirpython pose_app_limbo.py --camera 1 imagen horizontal 16:9 a la cámara
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    win = "limbo"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    if args.fullscreen:
        cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    else:
        w0, h0 = args.ancho // 2, args.alto // 2
        cv2.resizeWindow(win, *((h0, w0) if args.girar != "no" else (w0, h0)))

    ss = Sesion(db, meta, Photos(), args.ancho, args.alto,
                sound_path=None if args.sin_sonido else prepare_sound())
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if args.rotar_camara == "derecha":
            frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
        elif args.rotar_camara == "izquierda":
            frame = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
        view = process(frame, analyzer, ss)
        if args.girar == "derecha":
            view = cv2.rotate(view, cv2.ROTATE_90_CLOCKWISE)
        elif args.girar == "izquierda":
            view = cv2.rotate(view, cv2.ROTATE_90_COUNTERCLOCKWISE)
        cv2.imshow(win, view)
        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), 27):
            break
        if key == ord("s"):
            ss.show_skel = not ss.show_skel
        if key == ord("f"):
            full = cv2.getWindowProperty(win, cv2.WND_PROP_FULLSCREEN) == cv2.WINDOW_FULLSCREEN
            cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN,
                                  cv2.WINDOW_NORMAL if full else cv2.WINDOW_FULLSCREEN)
        if key == 32:
            skip(ss, time.time())
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
