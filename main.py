# PyOut Lite v0.5: Python and Kivy live INSIDE this app (no Termux, no Ubuntu).
# Type Python, press Run. Plain scripts print here. Kivy apps (App().run()) open as a full
# screen on the phone's real graphics chip, with a Back button to return to this editor.
import json
import re
import sys
import threading
import traceback
import urllib.request

import kivy.base
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

SAMPLES = {'Hello (text)': '# Edit me, then press Run.\nprint("Hello from Python inside the app!")\nimport sys, math\nprint("python", sys.version.split()[0])\nprint("sqrt(2) =", round(math.sqrt(2), 4))\nfor i in range(1, 4):\n    print("count", i)\n', 'Kivy counter': "# Kivy in PyOut: a counter. Open the Desktop tab to touch it.\n# Install once:  pip install kivy   and   apt install -y libmtdev1t64\nfrom kivy.app import App\nfrom kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.button import Button\nfrom kivy.uix.label import Label\n\n\nclass CounterApp(App):\n    def build(self):\n        self.n = 0\n        root = BoxLayout(orientation='vertical', padding=24, spacing=18)\n        self.label = Label(text='0', font_size=140)\n        add = Button(text='+1', font_size=56, size_hint=(1, 0.25))\n        reset = Button(text='Reset', font_size=36, size_hint=(1, 0.15))\n        add.bind(on_release=self.add)\n        reset.bind(on_release=self.reset)\n        for w in (self.label, add, reset):\n            root.add_widget(w)\n        return root\n\n    def add(self, *_):\n        self.n += 1\n        self.label.text = str(self.n)\n\n    def reset(self, *_):\n        self.n = 0\n        self.label.text = '0'\n\n\nCounterApp().run()\n", 'Kivy paint': "# Kivy in PyOut: finger painting. Draw with your finger, pick a color, clear.\nfrom kivy.app import App\nfrom kivy.graphics import Color, Line\nfrom kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.button import Button\nfrom kivy.uix.widget import Widget\n\n\nclass Board(Widget):\n    color = (1, 0.6, 0.1)\n\n    def on_touch_down(self, touch):\n        if not self.collide_point(*touch.pos):\n            return False\n        with self.canvas:\n            Color(*self.color)\n            touch.ud['line'] = Line(points=[touch.x, touch.y], width=4)\n        return True\n\n    def on_touch_move(self, touch):\n        if 'line' in touch.ud:\n            touch.ud['line'].points += [touch.x, touch.y]\n            return True\n        return False\n\n\nclass PaintApp(App):\n    def build(self):\n        root = BoxLayout(orientation='vertical')\n        self.board = Board()\n        bar = BoxLayout(size_hint=(1, 0.12))\n        for name, col in (('Orange', (1, .6, .1)), ('Blue', (.2, .6, 1)), ('Green', (.3, .9, .4)), ('White', (1, 1, 1))):\n            b = Button(text=name)\n            b.bind(on_release=lambda _b, c=col: setattr(self.board, 'color', c))\n            bar.add_widget(b)\n        clear = Button(text='Clear')\n        clear.bind(on_release=lambda _b: self.board.canvas.clear())\n        bar.add_widget(clear)\n        root.add_widget(self.board)\n        root.add_widget(bar)\n        return root\n\n\nPaintApp().run()\n", 'Kivy pictures': '# Kivy in PyOut: picture viewer (like Kivy\'s "pictures" example, no extra files needed).\n# Drag a photo with your finger. The buttons rotate or resize the photo you touched last.\n# Real photos: put .jpg/.png files in an "images" folder next to this script, or it uses your\n# newest camera photos from /sdcard/DCIM/Camera. If there are none, it draws colored samples.\nimport glob\nimport os\nimport random\nfrom kivy.app import App\nfrom kivy.core.window import Window\nfrom kivy.graphics import Color, Ellipse, Rectangle\nfrom kivy.uix.boxlayout import BoxLayout\nfrom kivy.uix.button import Button\nfrom kivy.uix.floatlayout import FloatLayout\nfrom kivy.uix.image import Image\nfrom kivy.uix.label import Label\nfrom kivy.uix.scatter import Scatter\n\nW, H = 300, 230\n\n\nclass Photo(Scatter):\n    def __init__(self, source=None, tint=(0.3, 0.6, 1.0), caption=\'\', **kw):\n        super().__init__(size=(W, H), size_hint=(None, None), do_scale=True, do_rotation=True, **kw)\n        with self.canvas.before:\n            Color(0, 0, 0, 0.35)\n            Rectangle(pos=(-5, -9), size=(W + 10, H + 10))      # shadow\n            Color(1, 1, 1, 1)\n            Rectangle(pos=(0, 0), size=(W, H))                  # white frame\n        if source:\n            self.add_widget(Image(source=source, pos=(10, 10), size=(W - 20, H - 20),\n                                  size_hint=(None, None), fit_mode=\'cover\'))\n        else:\n            with self.canvas:\n                Color(*tint)\n                Rectangle(pos=(10, 10), size=(W - 20, H - 20))\n                Color(1, 1, 1, 0.85)\n                Ellipse(pos=(W * 0.55, H * 0.5), size=(70, 70))\n                Color(0, 0, 0, 0.25)\n                Ellipse(pos=(25, 20), size=(150, 90))\n            self.add_widget(Label(text=caption, pos=(10, 10), size=(W - 20, 40), size_hint=(None, None)))\n\n    def on_touch_down(self, touch):\n        if self.collide_point(*touch.pos):\n            App.get_running_app().selected = self\n            parent = self.parent\n            if parent is not None and parent.children and parent.children[0] is not self:\n                parent.remove_widget(self)                      # bring this photo to the front\n                parent.add_widget(self)\n        return super().on_touch_down(touch)\n\n\nclass PicturesApp(App):\n    selected = None\n\n    def build(self):\n        Window.clearcolor = (0.10, 0.12, 0.18, 1)\n        self.field = FloatLayout()\n        self.n = 0\n        files = sorted(glob.glob(os.path.join(os.getcwd(), \'images\', \'*.jp*g\')) + glob.glob(os.path.join(os.getcwd(), \'images\', \'*.png\')))\n        if not files:\n            cam = glob.glob(\'/sdcard/DCIM/Camera/*.jp*g\')\n            files = sorted(cam, key=os.path.getmtime, reverse=True)[:4]\n        for f in files[:5]:\n            self.add_photo(source=f)\n        if not files:\n            for name, col in ((\'Sunrise\', (1, .55, .2)), (\'Ocean\', (.2, .55, 1)), (\'Forest\', (.25, .75, .4))):\n                self.add_photo(tint=col, caption=name)\n        bar = BoxLayout(size_hint=(1, None), height=90)\n        for text, fn in ((\'Rotate\', lambda: self.change(rotation=15)), (\'Bigger\', lambda: self.change(scale=1.15)),\n                         (\'Smaller\', lambda: self.change(scale=1 / 1.15)), (\'Add\', lambda: self.add_photo(\n                             tint=(random.random() * .7 + .2, random.random() * .7 + .2, random.random() * .7 + .2), caption=\'New\'))):\n            b = Button(text=text, font_size=26)\n            b.bind(on_release=lambda _b, f=fn: f())\n            bar.add_widget(b)\n        root = FloatLayout()\n        root.add_widget(self.field)\n        root.add_widget(bar)\n        return root\n\n    def add_photo(self, **kw):\n        w = Window.width or 400\n        h = Window.height or 700\n        p = Photo(pos=(random.randint(10, max(11, int(w - W - 10))), random.randint(110, max(111, int(h - H - 10)))),\n                  rotation=random.randint(-25, 25), **kw)\n        self.field.add_widget(p)\n        self.selected = p\n\n    def change(self, rotation=0, scale=1.0):\n        p = self.selected\n        if p is None:\n            return\n        p.rotation += rotation\n        p.scale = min(3.0, max(0.3, p.scale * scale))\n\n\nPicturesApp().run()\n'}

SAMPLES['GPS (plyer)'] = "from kivy.lang import Builder\nfrom plyer import gps\nfrom kivy.app import App\nfrom kivy.properties import StringProperty\nfrom kivy.clock import mainthread\n\nkv = '''\nBoxLayout:\n    orientation: 'vertical'\n    Label:\n        text: app.gps_location\n    Label:\n        text: app.gps_status\n    BoxLayout:\n        size_hint_y: None\n        height: '48dp'\n        padding: '4dp'\n        ToggleButton:\n            text: 'Start' if self.state == 'normal' else 'Stop'\n            on_state:\n                app.start(1000, 0) if self.state == 'down' else app.stop()\n'''\n\n\nclass GpsTest(App):\n    gps_location = StringProperty()\n    gps_status = StringProperty('Press Start to get GPS location updates')\n\n    def build(self):\n        try:\n            gps.configure(on_location=self.on_location, on_status=self.on_status)\n        except NotImplementedError:\n            self.gps_status = 'GPS is not available here'\n        return Builder.load_string(kv)\n\n    def start(self, minTime, minDistance):\n        gps.start(minTime, minDistance)\n\n    def stop(self):\n        gps.stop()\n\n    @mainthread\n    def on_location(self, **kwargs):\n        self.gps_location = '\\n'.join('{}={}'.format(k, v) for k, v in kwargs.items())\n\n    @mainthread\n    def on_status(self, stype, status):\n        self.gps_status = 'type={}\\n{}'.format(stype, status)\n\n\nGpsTest().run()\n"

BG = (0.11, 0.12, 0.16, 1)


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
        self.menu = Spinner(text='Samples', values=list(SAMPLES), font_size=sp(15), size_hint=(0.34, 1))
        self.menu.bind(text=self.pick)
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
        for w in (bar, self.code, self.scroll):
            self.ui.add_widget(w)
        self.backbtn = Button(text='< Back', font_size=sp(16), size_hint=(None, None), size=(sp(90), sp(44)),
                              pos_hint={'right': 1, 'top': 1}, background_color=(0.9, 0.35, 0.2, 0.9))
        self.backbtn.bind(on_release=self.back)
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
        if name in SAMPLES:
            self.code.text = SAMPLES[name]
            self.set_out('')

    # ---- running code
    def manual_run(self, *_):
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

    def run_code(self, *_):
        self.set_out('')
        self.ask_permissions(self.code.text)
        real_run, real_touch = App.run, kivy.base.runTouchApp
        App.run = lambda ua: self.show_app(ua)
        kivy.base.runTouchApp = lambda widget=None, *a, **k: self.show_root(widget)
        env = {'__name__': '__main__'}
        try:
            exec(compile(self.code.text, '<pyout-lite>', 'exec'), env)
        except SystemExit:
            pass
        except Exception:
            self.append(traceback.format_exc())
        finally:
            App.run, kivy.base.runTouchApp = real_run, real_touch
        if self.from_pyout and getattr(self, 'shown', None) is None:
            Clock.schedule_once(lambda dt: self.finish(), 0.3)      # no Kivy screen: done, go back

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
