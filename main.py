# PyOut Lite v0.1: Python and Kivy live INSIDE this app (no Termux, no Ubuntu).
# Type Python code, press Run, see the output. Kivy draws with the phone's real graphics chip.
import io
import traceback
from contextlib import redirect_stdout, redirect_stderr

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

STARTER = '''# Edit me, then press Run.
print("Hello from Python inside the app!")
import sys, math
print("python", sys.version.split()[0])
print("sqrt(2) =", round(math.sqrt(2), 4))
for i in range(1, 4):
    print("count", i)
'''


class LiteApp(App):
    title = "PyOut Lite"

    def build(self):
        Window.clearcolor = (0.11, 0.12, 0.16, 1)
        root = BoxLayout(orientation='vertical', padding=6, spacing=6)
        self.code = TextInput(text=STARTER, font_name='RobotoMono-Regular', font_size=sp(14),
                              background_color=(0.16, 0.17, 0.22, 1), foreground_color=(1, 1, 1, 1),
                              cursor_color=(1, 0.6, 0.1, 1), size_hint=(1, 0.5))
        bar = BoxLayout(size_hint=(1, None), height=sp(48), spacing=6)
        run = Button(text='Run', font_size=sp(18), background_color=(0.2, 0.7, 0.3, 1))
        clear = Button(text='Clear output', font_size=sp(16))
        run.bind(on_release=self.run_code)
        clear.bind(on_release=lambda *_: self.show(''))
        bar.add_widget(run)
        bar.add_widget(clear)
        self.out = Label(text='', font_size=sp(13), font_name='RobotoMono-Regular', color=(0.85, 1, 0.85, 1),
                         size_hint_y=None, halign='left', valign='top', markup=False)
        self.out.bind(width=lambda w, v: setattr(w, 'text_size', (v, None)))
        self.out.bind(texture_size=lambda w, v: setattr(w, 'height', max(v[1], 50)))
        scroll = ScrollView(size_hint=(1, 0.5))
        scroll.add_widget(self.out)
        for w in (self.code, bar, scroll):
            root.add_widget(w)
        return root

    def show(self, text):
        self.out.text = text

    def run_code(self, *_):
        buf = io.StringIO()
        env = {'__name__': '__main__'}
        try:
            with redirect_stdout(buf), redirect_stderr(buf):
                exec(compile(self.code.text, '<pyout-lite>', 'exec'), env)
        except Exception:
            buf.write(traceback.format_exc())
        self.show(buf.getvalue() or '(no output)')


if __name__ == '__main__':
    LiteApp().run()
