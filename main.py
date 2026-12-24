# PyOut Lite v0.9.7: Python and Kivy live INSIDE this app (no Termux, no Ubuntu).
# New in 0.6: scripts that need libraries Lite does not carry (TensorFlow, PyTorch, OpenCV, numpy,
# scikit-learn, Open3D ...) are sent to the PyOut runner in Termux, and the output (text, pictures,
# even windows) comes back into this app. First line  # pyout: desktop  forces Termux,  # pyout: lite  forces Lite.
# New in 0.9: Samples lists EVERY official Kivy example (categories + one ALL list), plus the PyOut samples.
# The examples ride inside the app as kivy_examples.zip and are unpacked on first start (Android's build turns .py into .pyc).
# New in 0.9.7: emoji show up instead of boxes (black and white).
# New in 0.9.6: Android is asked only for the file types a program really opens (video / music / photos), and a 'No' really blocks the run.
# New in 0.9.5: a script that reads /sdcard or /storage files makes Android ask for storage access first; Samples has a Bad Apple video player.
# New in 0.9.3: a program that needs a module Lite does not carry gets a short plain message, not a traceback.
# Type Python, press Run. Plain scripts print here. Kivy apps (App().run()) open as a full
# screen on the phone's real graphics chip, with a Back button to return to this editor.
import ast
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import threading
import time
import traceback
import types
import urllib.request
import zipfile

import kivy.base
from kivy.app import App
from kivy.clock import Clock
from kivy.core.image import Image as CoreImage
from kivy.core.window import Window
from kivy.metrics import sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.core.text import LabelBase

# Roboto + Noto Emoji, made by the GitHub Action (.github/make_fonts.py).
# Registering under Kivy's own font names also covers the programs you run.
_FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')


def _font(name):
    return os.path.join(_FONTS, name + '-Emoji.ttf')


if os.path.exists(_font('Roboto-Regular')):
    LabelBase.register('Roboto', fn_regular=_font('Roboto-Regular'), fn_bold=_font('Roboto-Bold'))
    LabelBase.register('RobotoMono-Regular', fn_regular=_font('RobotoMono-Regular'))

SAMPLES = {'Hello (text)': '# Edit me, then press Run.\nprint("Hello from Python inside the app!")\nimport sys, math\nprint("python", sys.version.split()[0])\nprint("sqrt(2) =", round(math.sqrt(2), 4))\nfor i in range(1, 4):\n    print("count", i)\n', 'Kivy counter': "# Kivy in PyOut: a counter. Open the Desktop tab to touch it.\n# Install once:  pip install kivy   and   apt install -y libmtdev1t64\nfrom kivy.app import App\nfrom kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.button import Button\nfrom kivy.uix.label import Label\n\n\nclass CounterApp(App):\n    def build(self):\n        self.n = 0\n        root = BoxLayout(orientation='vertical', padding=24, spacing=18)\n        self.label = Label(text='0', font_size=140)\n        add = Button(text='+1', font_size=56, size_hint=(1, 0.25))\n        reset = Button(text='Reset', font_size=36, size_hint=(1, 0.15))\n        add.bind(on_release=self.add)\n        reset.bind(on_release=self.reset)\n        for w in (self.label, add, reset):\n            root.add_widget(w)\n        return root\n\n    def add(self, *_):\n        self.n += 1\n        self.label.text = str(self.n)\n\n    def reset(self, *_):\n        self.n = 0\n        self.label.text = '0'\n\n\nCounterApp().run()\n", 'Kivy paint': "# Kivy in PyOut: finger painting. Draw with your finger, pick a color, clear.\nfrom kivy.app import App\nfrom kivy.graphics import Color, Line\nfrom kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.button import Button\nfrom kivy.uix.widget import Widget\n\n\nclass Board(Widget):\n    color = (1, 0.6, 0.1)\n\n    def on_touch_down(self, touch):\n        if not self.collide_point(*touch.pos):\n            return False\n        with self.canvas:\n            Color(*self.color)\n            touch.ud['line'] = Line(points=[touch.x, touch.y], width=4)\n        return True\n\n    def on_touch_move(self, touch):\n        if 'line' in touch.ud:\n            touch.ud['line'].points += [touch.x, touch.y]\n            return True\n        return False\n\n\nclass PaintApp(App):\n    def build(self):\n        root = BoxLayout(orientation='vertical')\n        self.board = Board()\n        bar = BoxLayout(size_hint=(1, 0.12))\n        for name, col in (('Orange', (1, .6, .1)), ('Blue', (.2, .6, 1)), ('Green', (.3, .9, .4)), ('White', (1, 1, 1))):\n            b = Button(text=name)\n            b.bind(on_release=lambda _b, c=col: setattr(self.board, 'color', c))\n            bar.add_widget(b)\n        clear = Button(text='Clear')\n        clear.bind(on_release=lambda _b: self.board.canvas.clear())\n        bar.add_widget(clear)\n        root.add_widget(self.board)\n        root.add_widget(bar)\n        return root\n\n\nPaintApp().run()\n", 'Kivy pictures': '# Kivy in PyOut: picture viewer (like Kivy\'s "pictures" example, no extra files needed).\n# Drag a photo with your finger. The buttons rotate or resize the photo you touched last.\n# Real photos: put .jpg/.png files in an "images" folder next to this script, or it uses your\n# newest camera photos from /sdcard/DCIM/Camera. If there are none, it draws colored samples.\nimport glob\nimport os\nimport random\nfrom kivy.app import App\nfrom kivy.core.window import Window\nfrom kivy.graphics import Color, Ellipse, Rectangle\nfrom kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.button import Button\nfrom kivy.uix.floatlayout import FloatLayout\nfrom kivy.uix.image import Image\nfrom kivy.uix.label import Label\nfrom kivy.uix.scatter import Scatter\n\nW, H = 300, 230\n\n\nclass Photo(Scatter):\n    def __init__(self, source=None, tint=(0.3, 0.6, 1.0), caption=\'\', **kw):\n        super().__init__(size=(W, H), size_hint=(None, None), do_scale=True, do_rotation=True, **kw)\n        with self.canvas.before:\n            Color(0, 0, 0, 0.35)\n            Rectangle(pos=(-5, -9), size=(W + 10, H + 10))      # shadow\n            Color(1, 1, 1, 1)\n            Rectangle(pos=(0, 0), size=(W, H))                  # white frame\n        if source:\n            self.add_widget(Image(source=source, pos=(10, 10), size=(W - 20, H - 20),\n                                  size_hint=(None, None), fit_mode=\'cover\'))\n        else:\n            with self.canvas:\n                Color(*tint)\n                Rectangle(pos=(10, 10), size=(W - 20, H - 20))\n                Color(1, 1, 1, 0.85)\n                Ellipse(pos=(W * 0.55, H * 0.5), size=(70, 70))\n                Color(0, 0, 0, 0.25)\n                Ellipse(pos=(25, 20), size=(150, 90))\n            self.add_widget(Label(text=caption, pos=(10, 10), size=(W - 20, 40), size_hint=(None, None)))\n\n    def on_touch_down(self, touch):\n        if self.collide_point(*touch.pos):\n            App.get_running_app().selected = self\n            parent = self.parent\n            if parent is not None and parent.children and parent.children[0] is not self:\n                parent.remove_widget(self)                      # bring this photo to the front\n                parent.add_widget(self)\n        return super().on_touch_down(touch)\n\n\nclass PicturesApp(App):\n    selected = None\n\n    def build(self):\n        Window.clearcolor = (0.10, 0.12, 0.18, 1)\n        self.field = FloatLayout()\n        self.n = 0\n        files = sorted(glob.glob(os.path.join(os.getcwd(), \'images\', \'*.jp*g\')) + glob.glob(os.path.join(os.getcwd(), \'images\', \'*.png\')))\n        if not files:\n            cam = glob.glob(\'/sdcard/DCIM/Camera/*.jp*g\')\n            files = sorted(cam, key=os.path.getmtime, reverse=True)[:4]\n        for f in files[:5]:\n            self.add_photo(source=f)\n        if not files:\n            for name, col in ((\'Sunrise\', (1, .55, .2)), (\'Ocean\', (.2, .55, 1)), (\'Forest\', (.25, .75, .4))):\n                self.add_photo(tint=col, caption=name)\n        bar = BoxLayout(size_hint=(1, None), height=90)\n        for text, fn in ((\'Rotate\', lambda: self.change(rotation=15)), (\'Bigger\', lambda: self.change(scale=1.15)),\n                         (\'Smaller\', lambda: self.change(scale=1 / 1.15)), (\'Add\', lambda: self.add_photo(\n                             tint=(random.random() * .7 + .2, random.random() * .7 + .2, random.random() * .7 + .2), caption=\'New\'))):\n            b = Button(text=text, font_size=26)\n            b.bind(on_release=lambda _b, f=fn: f())\n            bar.add_widget(b)\n        root = FloatLayout()\n        root.add_widget(self.field)\n        root.add_widget(bar)\n        return root\n\n    def add_photo(self, **kw):\n        w = Window.width or 400\n        h = Window.height or 700\n        p = Photo(pos=(random.randint(10, max(11, int(w - W - 10))), random.randint(110, max(111, int(h - H - 10)))),\n                  rotation=random.randint(-25, 25), **kw)\n        self.field.add_widget(p)\n        self.selected = p\n\n    def change(self, rotation=0, scale=1.0):\n        p = self.selected\n        if p is None:\n            return\n        p.rotation += rotation\n        p.scale = min(3.0, max(0.3, p.scale * scale))\n\n\nPicturesApp().run()\n'}

SAMPLES['GPS (plyer)'] = "from kivy.lang import Builder\nfrom plyer import gps\nfrom kivy.app import App\nfrom kivy.properties import StringProperty\nfrom kivy.clock import mainthread\n\nkv = '''\nBoxLayout:\n    orientation: 'vertical'\n    Label:\n        text: app.gps_location\n    Label:\n        text: app.gps_status\n    BoxLayout:\n        size_hint_y: None\n        height: '48dp'\n        padding: '4dp'\n        ToggleButton:\n            text: 'Start' if self.state == 'normal' else 'Stop'\n            on_state:\n                app.start(1000, 0) if self.state == 'down' else app.stop()\n'''\n\n\nclass GpsTest(App):\n    gps_location = StringProperty()\n    gps_status = StringProperty('Press Start to get GPS location updates')\n\n    def build(self):\n        try:\n            gps.configure(on_location=self.on_location, on_status=self.on_status)\n        except NotImplementedError:\n            self.gps_status = 'GPS is not available here'\n        return Builder.load_string(kv)\n\n    def start(self, minTime, minDistance):\n        gps.start(minTime, minDistance)\n\n    def stop(self):\n        gps.stop()\n\n    @mainthread\n    def on_location(self, **kwargs):\n        self.gps_location = '\\n'.join('{}={}'.format(k, v) for k, v in kwargs.items())\n\n    @mainthread\n    def on_status(self, stype, status):\n        self.gps_status = 'type={}\\n{}'.format(stype, status)\n\n\nGpsTest().run()\n"

SAMPLES['Bad Apple (video)'] = r'''# BAD APPLE video player (Kivy + ffpyplayer).
# Put bad_apple.mp4 in your Download folder. Volume up! Tap the screen to pause / play.
import os
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label

PATH = '/sdcard/Download/bad_apple.mp4'


def keep_awake():
    try:                                  # the screen must not switch off during a 3.5 minute video
        from android.runnable import run_on_ui_thread
        from jnius import autoclass

        @run_on_ui_thread
        def go():
            autoclass('org.kivy.android.PythonActivity').mActivity.getWindow().addFlags(128)   # KEEP_SCREEN_ON
        go()
    except Exception:
        pass


def mmss(t):
    t = max(0, int(t or 0))
    return '%d:%02d' % (t // 60, t % 60)


class PlayerApp(App):
    def build(self):
        Window.clearcolor = (0, 0, 0, 1)
        keep_awake()
        root = BoxLayout(orientation='vertical')
        self.info = Label(text='', font_size=sp(15), size_hint=(1, None), height=sp(36), color=(0.8, 0.8, 0.8, 1))
        try:
            from kivy.core.video import Video as Provider
            provider = Provider.__name__
        except Exception:
            provider = 'none'
        if provider == 'VideoNull' or provider == 'none':
            root.add_widget(Label(text='This build has no video decoder.', font_size=sp(18)))
            return root
        if not os.path.exists(PATH):
            root.add_widget(Label(text='Video not found:\n' + PATH + '\n\nPut bad_apple.mp4 in your Download folder,\n'
                                  'allow storage access, and press Run again.', font_size=sp(16), halign='center'))
            return root
        from kivy.uix.video import Video
        self.video = Video(source=PATH, state='play', options={'eos': 'stop'})
        self.video.bind(on_touch_down=self.tap)
        root.add_widget(self.video)
        root.add_widget(self.info)
        Clock.schedule_interval(self.tick, 0.5)
        return root

    def tap(self, video, touch):
        if not video.collide_point(*touch.pos):
            return False
        video.state = 'pause' if video.state == 'play' else 'play'   # (after the end, a tap plays it again)
        return True

    def tick(self, dt):
        v = self.video
        self.info.text = '%s  %s / %s    (tap = pause / play)' % ('PLAYING' if v.state == 'play' else 'PAUSED',
                                                                  mmss(v.position), mmss(v.duration))


PlayerApp().run()
'''

BG = (0.11, 0.12, 0.16, 1)
EXAMPLES_ENTRY = 'Kivy examples...'

RUNNER = 'http://127.0.0.1:8765'            # the PyOut runner in Termux
LITE_MODS = {'kivy', 'plyer', 'jnius', 'android'}
REMOTE_FILE = 'from_lite/lite_run.py'       # where the runner keeps the script Lite sends


def http(path, data=None, timeout=3):
    body = None if data is None else json.dumps(data).encode('utf-8')
    req = urllib.request.Request(RUNNER + path, data=body, headers={'Content-Type': 'application/json'})
    return urllib.request.urlopen(req, timeout=timeout).read()


def lite_can_import(name):
    if name in LITE_MODS or name in getattr(sys, 'stdlib_module_names', ()):
        return True
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def where_to_run(code):
    """'lite' or 'termux'. A first-line comment wins; otherwise Termux if any import is missing in Lite."""
    m = re.search(r'^\s*#\s*pyout\s*:\s*(desktop|lite)', code, re.M | re.I)
    if m:
        return 'termux' if m.group(1).lower() == 'desktop' else 'lite'
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return 'lite'                      # let Lite show the syntax error
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name.split('.')[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module.split('.')[0]]
        for n in names:
            if not lite_can_import(n):
                return 'termux'
    return 'lite'


class FrameView(Image):
    """Shows the picture the Termux runner draws (plots, OpenCV, pygame, windows) and forwards touches."""

    def __init__(self, app, **kw):
        super().__init__(fit_mode='contain', **kw)
        self.app = app
        self.last_move = 0

    def to_frame(self, touch):
        if not self.texture:
            return None
        tw, th = self.texture.size
        nw, nh = self.norm_image_size
        if nw <= 0 or nh <= 0:
            return None
        px = (touch.x - (self.center_x - nw / 2.0)) / nw * tw
        py = (self.center_y + nh / 2.0 - touch.y) / nh * th
        if 0 <= px <= tw and 0 <= py <= th:
            return int(px), int(py)
        return None

    def send(self, kind, touch):
        p = self.to_frame(touch)
        if p is not None and self.app.remote:
            self.app.post_event({'t': kind, 'x': p[0], 'y': p[1]})

    def on_touch_down(self, touch):
        if self.height > 1 and self.collide_point(*touch.pos) and self.to_frame(touch) is not None:
            touch.grab(self)
            self.send('down', touch)
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if touch.grab_current is self:
            now = time.time()
            if now - self.last_move > 0.04:
                self.last_move = now
                self.send('move', touch)
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            self.send('up', touch)
            return True
        return super().on_touch_up(touch)


class Out:
    """Replaces sys.stdout / sys.stderr: everything printed lands in the output box."""

    def __init__(self, app):
        self.app = app

    def write(self, s):
        if s:
            Clock.schedule_once(lambda dt, s=s: self.app.append(s), 0)

    def flush(self):
        pass


class LiteApp(App):
    title = "PyOut Lite"
    user_app = None
    from_pyout = False

    def build(self):
        Window.clearcolor = BG
        try:
            Window.softinput_mode = 'resize'          # the layout shrinks above the keyboard
        except Exception:
            pass
        self.ui = BoxLayout(orientation='vertical', padding=6, spacing=6)
        bar = BoxLayout(size_hint=(1, None), height=sp(48), spacing=6)
        self.menu = Button(text='Samples', font_size=sp(15), size_hint=(0.34, 1))
        self.menu.bind(on_release=self.show_examples)
        run = Button(text='Run', font_size=sp(18), background_color=(0.2, 0.7, 0.3, 1), size_hint=(0.22, 1))
        clear = Button(text='Clear', font_size=sp(15), size_hint=(0.2, 1))
        frompy = Button(text='From PyOut', font_size=sp(13), background_color=(0.25, 0.45, 0.9, 1), size_hint=(0.24, 1))
        frompy.bind(on_release=lambda *_: self.pull(True))
        run.bind(on_release=self.manual_run)
        clear.bind(on_release=lambda *_: self.set_out(''))
        for w in (self.menu, run, clear, frompy):
            bar.add_widget(w)
        self.code = TextInput(text=SAMPLES['Hello (text)'], font_name='RobotoMono-Regular', font_size=sp(14),
                              background_color=(0.16, 0.17, 0.22, 1), foreground_color=(1, 1, 1, 1),
                              cursor_color=(1, 0.6, 0.1, 1), size_hint=(1, 0.55))
        self.out = Label(text='', font_size=sp(13), font_name='RobotoMono-Regular', color=(0.85, 1, 0.85, 1),
                         size_hint_y=None, halign='left', valign='top')
        self.out.bind(width=lambda w, v: setattr(w, 'text_size', (v, None)))
        self.out.bind(texture_size=lambda w, v: setattr(w, 'height', max(v[1], 50)))
        self.scroll = ScrollView(size_hint=(1, 0.45))
        self.scroll.add_widget(self.out)
        self.run_btn = run
        self.frame = FrameView(self, size_hint=(1, None), height=0)
        self.inrow = BoxLayout(size_hint=(1, None), height=0, spacing=6)
        self.inbox = TextInput(multiline=False, hint_text='input() text...', font_size=sp(14),
                               background_color=(0.16, 0.17, 0.22, 1), foreground_color=(1, 1, 1, 1))
        self.inbox.bind(on_text_validate=lambda *_: self.send_stdin())
        sendb = Button(text='Send', font_size=sp(14), size_hint=(0.22, 1))
        sendb.bind(on_release=lambda *_: self.send_stdin())
        self.inrow.add_widget(self.inbox)
        self.inrow.add_widget(sendb)
        for w in (bar, self.code, self.frame, self.scroll, self.inrow):
            self.ui.add_widget(w)
        self.backbtn = Button(text='< Back', font_size=sp(16), size_hint=(None, None), size=(sp(90), sp(44)),
                              pos_hint={'right': 1, 'top': 1}, background_color=(0.9, 0.35, 0.2, 0.9))
        self.backbtn.bind(on_release=self.back)
        self.remote = False
        self.gen = 0
        self.last_ev = 0
        sys.stdout = sys.stderr = Out(self)
        Window.bind(on_keyboard=self.on_key)
        return self.ui

    # ---- PyOut handoff: PyOut (Termux) leaves the code at http://127.0.0.1:8765/lite/code
    def pull(self, last=False):
        def work():
            try:
                url = 'http://127.0.0.1:8765/lite/code' + ('?last=1' if last else '')
                d = json.loads(urllib.request.urlopen(url, timeout=3).read().decode('utf-8'))
            except Exception as e:
                if last:
                    Clock.schedule_once(lambda dt: self.append('PyOut is not running (%s)\n' % e), 0)
                return
            if d.get('pending') and d.get('code'):
                Clock.schedule_once(lambda dt: self.got(d), 0)
        threading.Thread(target=work, daemon=True).start()

    def got(self, d):
        if getattr(self, 'shown', None) is not None:
            self.back()
        self.code.text = d['code']
        self.menu.text = 'Samples'
        self.set_out('From PyOut: %s\n' % d.get('name', ''))
        self.pyname = d.get('name', '')
        self.from_pyout = True
        self.run_code()

    def on_start(self):
        self.pull()
        threading.Thread(target=self.unpack_examples, daemon=True).start()

    def on_pause(self):
        return True

    def on_resume(self):
        self.pull()

    # ---- output box
    def append(self, s):
        self.out.text += s
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.05)

    def set_out(self, s):
        self.out.text = s

    def pick(self, spinner, name):
        if name == EXAMPLES_ENTRY:
            Clock.schedule_once(lambda dt: setattr(self.menu, 'text', 'Samples'), 0)
            self.show_examples()
            return
        if name in SAMPLES:
            self.example_path = None
            self.code.text = SAMPLES[name]
            self.set_out('')

    # ---- Kivy examples (0.8): the official examples ride inside the app and run from their own folder
    example_path = None
    ex_saved = None

    unpacking = False

    def kivy_examples_root(self):
        """the unpacked official examples (or a plain kivy_examples folder next to main.py when run on a computer)"""
        here = os.path.dirname(os.path.abspath(__file__))
        for d in (os.path.join(self.user_data_dir, 'kivy_examples'), os.path.join(here, 'kivy_examples')):
            if os.path.isdir(d):
                for _dp, _dn, fn in os.walk(d):
                    if any(f.endswith('.py') for f in fn):
                        return d
        return ''

    def unpack_examples(self):
        """kivy_examples.zip (made by the build) -> the app's own folder, once. A zip is not touched by Android's .pyc step."""
        here = os.path.dirname(os.path.abspath(__file__))
        zp = os.path.join(here, 'kivy_examples.zip')
        dest = os.path.join(self.user_data_dir, 'kivy_examples')
        try:
            if not os.path.isfile(zp):
                return
            want = str(os.path.getsize(zp))
            try:
                if open(os.path.join(dest, '.unpacked')).read() == want:
                    return
            except Exception:
                pass
            self.unpacking = True
            tmp = dest + '.tmp'
            shutil.rmtree(tmp, ignore_errors=True)
            shutil.rmtree(dest, ignore_errors=True)
            with zipfile.ZipFile(zp) as z:
                z.extractall(tmp)
            with open(os.path.join(tmp, '.unpacked'), 'w') as f:
                f.write(want)
            os.rename(tmp, dest)
        except Exception:
            err = traceback.format_exc()
            Clock.schedule_once(lambda dt: self.append('[could not unpack the Kivy examples]\n' + err), 0)
        finally:
            self.unpacking = False

    def examples_debug(self):
        here = os.path.dirname(os.path.abspath(__file__))
        try:
            ls = sorted(os.listdir(here))[:30]
        except Exception:
            ls = []
        return '[kivy examples] zip in app: %s | unpacked: %s | folder %s: %s\n' % (
            os.path.isfile(os.path.join(here, 'kivy_examples.zip')),
            os.path.isdir(os.path.join(self.user_data_dir, 'kivy_examples')), here, ls)

    def kivy_example_list(self):
        """EVERY official Kivy example -> {category: [(label, path), ...]}.
        A folder that has a main.py is ONE example (its other .py files are helpers it imports);
        any other folder lists each of its .py files."""
        root = self.kivy_examples_root()
        cats = {}
        if not root:
            return cats
        skip = ('setup.py', 'conftest.py')
        for dp, dn, fn in os.walk(root):
            dn[:] = sorted(d for d in dn if not d.startswith(('__', '.')))
            rel = os.path.relpath(dp, root).replace(os.sep, '/')
            parts = [] if rel == '.' else rel.split('/')
            pys = sorted(f for f in fn if f.endswith('.py') and f not in skip and not f.startswith('__'))
            if not pys:
                continue
            cat = parts[0] if parts else 'misc'
            if 'main.py' in pys and parts:
                label = '/'.join(parts[1:]) or parts[0]
                cats.setdefault(cat, []).append((label, os.path.join(dp, 'main.py')))
                dn[:] = []                  # its subfolders are this example's own data / modules
            else:
                for f in pys:
                    cats.setdefault(cat, []).append(('/'.join(parts[1:] + [f]), os.path.join(dp, f)))
        for c in cats:
            cats[c].sort(key=lambda t: t[0].lower())
        return cats

    def open_sample(self, name, pop):
        """one of PyOut's own small samples (SAMPLES)"""
        pop.dismiss()
        self.example_path = None
        self.code.text = SAMPLES[name]
        self.set_out('')

    def show_examples(self, *_):
        """Samples: the PyOut samples, then every official Kivy example (by category, or ALL in one list)"""
        cats = self.kivy_example_list()
        total = sum(len(v) for v in cats.values())
        box = BoxLayout(orientation='vertical', spacing=6, padding=6)
        sv = ScrollView()
        inner = BoxLayout(orientation='vertical', size_hint_y=None, spacing=4)
        inner.bind(minimum_height=inner.setter('height'))
        sv.add_widget(inner)
        box.add_widget(sv)
        close = Button(text='Close', size_hint=(1, None), height=sp(46))
        box.add_widget(close)
        pop = Popup(title='Samples  (%d Kivy examples)' % total, content=box, size_hint=(0.94, 0.9))
        close.bind(on_release=lambda *_: pop.dismiss())

        def fill(items):
            inner.clear_widgets()
            for text, fn in items:
                b = Button(text=text, size_hint_y=None, height=sp(46), font_size=sp(15), halign='left',
                           shorten=True, shorten_from='left')
                b.bind(size=lambda w, v: setattr(w, 'text_size', (v[0] - sp(16), None)))
                b.bind(on_release=lambda _b, f=fn: f())
                inner.add_widget(b)
            sv.scroll_y = 1

        def show_cats():
            rows = [('PyOut samples  (%d)' % len(SAMPLES), show_own)]
            if cats:
                rows.append(('ALL Kivy examples  (%d)' % total, show_all))
                rows += [('%s  (%d)' % (c, len(cats[c])), (lambda c=c: show_items(c))) for c in sorted(cats)]
            else:
                rows.append(('Unpacking the examples... close this and open Samples again in a moment' if self.unpacking
                             else 'The Kivy examples are not inside this build.', lambda: None))
                self.append(self.examples_debug())
            fill(rows)

        def show_own():
            fill([('< back', show_cats)] + [(n, (lambda n=n: self.open_sample(n, pop))) for n in SAMPLES])

        def show_items(c):
            fill([('< back', show_cats)] + [(lab, (lambda p=p: self.open_example(p, pop))) for lab, p in cats[c]])

        def show_all():
            allx = sorted((('%s / %s' % (c, lab), p) for c in cats for lab, p in cats[c]), key=lambda t: t[0].lower())
            fill([('< back', show_cats)] + [(lab, (lambda p=p: self.open_example(p, pop))) for lab, p in allx])

        show_cats()
        pop.open()

    def open_example(self, path, pop):
        try:
            with open(path, encoding='utf-8', errors='replace') as fh:
                text = fh.read()
        except Exception:
            self.append(traceback.format_exc())
            return
        pop.dismiss()
        self.example_path = path
        self.code.text = text
        self.set_out('[Kivy example opened. Press Run. It runs from its own folder, so its .kv files and pictures are found.]\n')

    def enter_example(self):
        """run the code as if it sat in the example's folder (cwd, imports, kv lookup)"""
        p = self.example_path
        if not p:
            return None
        folder = os.path.dirname(p)
        self.ex_saved = (os.getcwd(), list(sys.path), sys.modules.get('__main__'))
        mod = types.ModuleType('__main__')
        mod.__file__ = p
        os.chdir(folder)
        sys.path.insert(0, folder)
        sys.modules['__main__'] = mod
        return mod.__dict__

    def leave_example(self):
        s, self.ex_saved = self.ex_saved, None
        if not s:
            return
        try:
            os.chdir(s[0])
        except Exception:
            pass
        sys.path[:] = s[1]
        if s[2] is not None:
            sys.modules['__main__'] = s[2]

    # ---- running code
    def manual_run(self, *_):
        if self.remote:
            self.stop_remote()
            return
        self.from_pyout = False
        self.run_code()

    def ask_permissions(self, code):
        """Android asks the user (once) the first time a script wants location."""
        if not re.search(r'gps|location', code, re.I):
            return
        try:
            from android.permissions import Permission, request_permissions
            request_permissions([Permission.ACCESS_FINE_LOCATION, Permission.ACCESS_COARSE_LOCATION])
        except Exception:
            pass

    def finish(self):
        """program is done: send what it printed to PyOut and go back to PyOut"""
        if not self.from_pyout:
            return
        self.from_pyout = False
        text = self.out.text
        name = getattr(self, 'pyname', '')

        def send():
            try:
                req = urllib.request.Request('http://127.0.0.1:8765/lite/done',
                                             data=json.dumps({'name': name, 'text': text}).encode('utf-8'),
                                             headers={'Content-Type': 'application/json'})
                urllib.request.urlopen(req, timeout=3).read()
            except Exception:
                pass
        t = threading.Thread(target=send, daemon=True)
        t.start()
        t.join(1.5)
        self.go_pyout()

    def go_pyout(self):
        """open the PyOut app again (used by Back when the code came from PyOut)"""
        try:
            from jnius import autoclass
            act = autoclass('org.kivy.android.PythonActivity').mActivity
            it = act.getPackageManager().getLaunchIntentForPackage('com.andy.pyout')
            if it is not None:
                act.startActivity(it)
        except Exception:
            pass

    # ---- camera (0.7): Android must allow the camera BEFORE a Kivy Camera widget starts
    CAMERA_RE = re.compile(r'kivy\.uix\.camera|\bCamera\s*[(:]|plyer.*camera', re.I)

    def camera_allowed(self):
        try:
            from android.permissions import Permission, check_permission
            return bool(check_permission(Permission.CAMERA))
        except Exception:
            return True                    # not Android (or no permission module): just go on

    def ask_camera_then(self, go):
        try:
            from android.permissions import Permission, request_permissions

            def done(perms, grants):       # called from another thread -> hop to the Kivy thread
                ok = bool(grants) and all(grants)
                Clock.schedule_once(lambda dt: go() if ok else self.append(
                    '[Camera not allowed. Press Run again and tap Allow, or turn the camera on for PyOut Lite in Android Settings > Apps.]\n'), 0)
            self.append('[This program uses the camera. Tap Allow, and it starts right after.]\n')
            request_permissions([Permission.CAMERA], done)
        except Exception:
            go()

    # ---- storage (0.9.5): Android must allow reading videos / photos / music BEFORE a script opens /sdcard files
    STORAGE_RE = re.compile(r'/sdcard|/storage/', re.I)

    MEDIA_KINDS = (
        ('video', 'android.permission.READ_MEDIA_VIDEO', r'\.(?:mp4|mkv|avi|mov|webm|3gp|mpg|mpeg|m4v)\b'),
        ('audio', 'android.permission.READ_MEDIA_AUDIO', r'\.(?:mp3|wav|ogg|m4a|flac|aac|opus|wma)\b'),
        ('images', 'android.permission.READ_MEDIA_IMAGES', r'\.(?:jpg|jpeg|png|webp|gif|bmp|heic)\b'),
    )

    def storage_perms(self, code=''):
        """only what this program needs: Android 13+ -> by file type it names; older Android -> the one storage permission"""
        try:
            from jnius import autoclass
            sdk = autoclass('android.os.Build$VERSION').SDK_INT
        except Exception:
            sdk = 0
        if sdk >= 33:
            need = [perm for _k, perm, rx in self.MEDIA_KINDS if re.search(rx, code or '', re.I)]
            return need or [perm for _k, perm, _rx in self.MEDIA_KINDS]      # no file type visible in the code: ask for all three
        return ['android.permission.READ_EXTERNAL_STORAGE']

    def storage_allowed(self, code=''):
        try:
            from android.permissions import check_permission
            return all(bool(check_permission(p)) for p in self.storage_perms(code))
        except Exception:
            return True                    # not Android (or no permission module): just go on

    def ask_storage_then(self, go, code=''):
        try:
            from android.permissions import request_permissions

            def done(perms, grants):       # called from another thread -> hop to the Kivy thread
                ok = bool(grants) and all(grants)      # the same rule as storage_allowed()
                Clock.schedule_once(lambda dt: go() if ok else self.append(
                    '[Storage not allowed. Press Run again and tap Allow, or turn on Photos and videos for PyOut Lite in Android Settings > Apps > PyOut Lite > Permissions.]\n'), 0)
            self.append('[This program reads files from your phone storage. Tap Allow, and it starts right after.]\n')
            request_permissions(self.storage_perms(code), done)
        except Exception:
            go()

    def run_code(self, *_):
        self.set_out('')
        self.show_frame(False)
        if not self.example_path and where_to_run(self.code.text) == 'termux':
            self.run_remote(self.code.text)
            return
        need_cam = bool(self.CAMERA_RE.search(self.code.text)) and not self.camera_allowed()
        need_sto = bool(self.STORAGE_RE.search(self.code.text)) and not self.storage_allowed(self.code.text)
        if need_cam:
            self.ask_camera_then((lambda: self.ask_storage_then(self.run_now, self.code.text)) if need_sto else self.run_now)
            return
        if need_sto:
            self.ask_storage_then(self.run_now, self.code.text)
            return
        self.run_now()

    MODULE_HINTS = {
        'freenect': 'It reads a Kinect sensor over USB, which a phone cannot do.',
        'twisted': 'It is a network server library that Lite does not include.',
        'zope': 'It is part of the Twisted network library, which Lite does not include.',
        'cv2': 'OpenCV is not in Lite.',
        'numpy': 'NumPy is not in Lite.',
        'scipy': 'SciPy is not in Lite.',
        'pandas': 'pandas is not in Lite.',
        'matplotlib': 'matplotlib is not in Lite.',
        'PIL': 'Pillow is not in Lite.',
        'torch': 'PyTorch is not in Lite.',
        'tensorflow': 'TensorFlow is not in Lite.',
        'open3d': 'Open3D is not in Lite.',
        'ffpyplayer': 'This build has no video decoder.',
    }

    def missing_module_message(self, e):
        """a short plain message instead of a traceback when a program needs a module Lite does not carry"""
        name = (getattr(e, 'name', None) or '').split('.')[0]
        if not name:
            return ''
        hint = self.MODULE_HINTS.get(name, 'PyOut Lite does not carry it.')
        if self.example_path:
            more = 'This example can only run inside Lite, so it cannot run here.'
        else:
            more = ('If PyOut (Termux) has it, put  # pyout: desktop  on the first line and press Run '
                    'to run this program there.')
        return '[This program needs the module "%s". %s %s]\n(details: %s)\n' % (name, hint, more, e)

    def run_now(self):
        self.ask_permissions(self.code.text)
        real_run, real_touch = App.run, kivy.base.runTouchApp
        App.run = lambda ua: self.show_app(ua)
        kivy.base.runTouchApp = lambda widget=None, *a, **k: self.show_root(widget)
        env = self.enter_example() or {'__name__': '__main__'}
        try:
            exec(compile(self.code.text, self.example_path or '<pyout-lite>', 'exec'), env)
        except SystemExit:
            pass
        except ModuleNotFoundError as e:
            self.append(self.missing_module_message(e) or traceback.format_exc())
        except Exception:
            self.append(traceback.format_exc())
        finally:
            App.run, kivy.base.runTouchApp = real_run, real_touch
        if getattr(self, 'shown', None) is None:
            self.leave_example()                  # no Kivy screen came up: undo the example folder now
        if self.from_pyout and getattr(self, 'shown', None) is None:
            Clock.schedule_once(lambda dt: self.finish(), 0.3)      # no Kivy screen: done, go back

    # ---- Termux bridge (0.6): heavy scripts run in the PyOut runner, output comes back here
    def run_remote(self, code):
        self.gen += 1
        gen = self.gen
        self.append('[Needs libraries Lite does not carry. Running in the PyOut runner (Termux)...]\n')
        send_code = code
        if re.search(r'^\s*(?:import|from)\s+kivy', code, re.M) and not re.search(r'^\s*#\s*pyout\s*:\s*desktop', code, re.M | re.I):
            send_code = '# pyout: desktop\n' + code            # keeps Kivy code in Termux (one extra first line)

        def work():
            try:
                http('/files', timeout=2)
            except Exception:
                Clock.schedule_once(lambda dt: self.no_runner(), 0)
                return
            try:
                http('/run', {'file': REMOTE_FILE, 'code': send_code}, timeout=8)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.append('Could not start it in Termux: %s\n' % e), 0)
                return
            Clock.schedule_once(lambda dt: self.set_remote(True), 0)
            n, misses = 0, 0
            while gen == self.gen:
                try:
                    d = json.loads(http('/console?since=%d' % n, timeout=4).decode('utf-8'))
                except Exception:
                    misses += 1
                    if misses > 5:
                        Clock.schedule_once(lambda dt: self.append('\n[lost contact with the PyOut runner]\n'), 0)
                        break
                    time.sleep(0.5)
                    continue
                misses = 0
                n = d.get('n', n)
                if d.get('text'):
                    Clock.schedule_once(lambda dt, t=d['text']: self.append(t), 0)
                showing = bool(d.get('cam') or d.get('pg') or d.get('gui') or d.get('mpl'))
                if showing:
                    try:
                        data = http('/frame', timeout=4)
                        Clock.schedule_once(lambda dt, b=data: self.set_frame(b), 0)
                    except Exception:
                        pass
                if not d.get('running'):
                    break
                time.sleep(0.12 if showing else 0.35)
            if gen == self.gen:
                Clock.schedule_once(lambda dt: self.set_remote(False), 0)
        threading.Thread(target=work, daemon=True).start()

    def set_remote(self, on):
        self.remote = on
        self.run_btn.text = 'Stop' if on else 'Run'
        self.run_btn.background_color = (0.85, 0.3, 0.25, 1) if on else (0.2, 0.7, 0.3, 1)
        self.inrow.height = sp(44) if on else 0
        if not on and self.from_pyout:
            self.finish()

    def stop_remote(self):
        def work():
            try:
                http('/stop', {}, timeout=3)
            except Exception:
                pass
        threading.Thread(target=work, daemon=True).start()

    def send_stdin(self):
        text = self.inbox.text
        self.inbox.text = ''

        def work():
            try:
                http('/stdin', {'text': text}, timeout=3)
            except Exception:
                pass
        threading.Thread(target=work, daemon=True).start()
        Clock.schedule_once(lambda dt: setattr(self.inbox, 'focus', True), 0.1)

    def post_event(self, d):
        if d.get('t') == 'move':
            if getattr(self, 'ev_busy', False):
                return
        self.ev_busy = d.get('t') == 'move'

        def work():
            try:
                http('/event', d, timeout=2)
            except Exception:
                pass
            self.ev_busy = False
        threading.Thread(target=work, daemon=True).start()

    def set_frame(self, data):
        try:
            tex = CoreImage(io.BytesIO(data), ext='jpg').texture
        except Exception:
            return
        self.show_frame(True)
        self.frame.texture = tex

    def show_frame(self, on):
        self.frame.height = Window.height * 0.40 if on else 0
        self.code.size_hint_y = 0.25 if on else 0.55
        if not on:
            self.frame.texture = None

    def no_runner(self):
        self.append("The PyOut runner is not running, so this script cannot run here.\n"
                    "Open Termux, start it with:  pyout   then come back and press Run again.\n")
        try:
            from jnius import autoclass
            act = autoclass('org.kivy.android.PythonActivity').mActivity
            it = act.getPackageManager().getLaunchIntentForPackage('com.termux')
            if it is not None:
                act.startActivity(it)
        except Exception:
            pass

    def show_app(self, ua):
        """what App().run() does here: build the user's app and put it on screen"""
        try:
            try:
                ua.load_config()
            except Exception:
                pass
            try:
                ua.load_kv(filename=ua.kv_file)
            except Exception:
                pass
            root = ua.build()
            if root is not None:
                ua.root = root
            ua.built = True
            ua.stop = lambda *a: self.back()
            App._running_app = ua
            self.user_app = ua
            self.show_root(ua.root)
            try:
                ua.dispatch('on_start')
            except Exception:
                self.append(traceback.format_exc())
        except Exception:
            self.append(traceback.format_exc())
            self.back()

    def show_root(self, root):
        if root is None:
            return
        self.shown = root
        Window.remove_widget(self.ui)
        Window.add_widget(root)
        Window.add_widget(self.backbtn)

    def back(self, *_):
        ua, self.user_app = self.user_app, None
        if ua is not None:
            try:
                ua.dispatch('on_stop')
            except Exception:
                pass
        for w in (getattr(self, 'shown', None), self.backbtn):
            if w is not None and w in Window.children:
                Window.remove_widget(w)
        self.shown = None
        self.leave_example()
        Window.clearcolor = BG
        if self.ui not in Window.children:
            Window.add_widget(self.ui)
        App._running_app = self
        self.finish()

    def on_key(self, window, key, *args):
        if key == 27 and getattr(self, 'shown', None) is not None:      # Android Back button
            self.back()
            return True
        return False


if __name__ == '__main__':
    LiteApp().run()
