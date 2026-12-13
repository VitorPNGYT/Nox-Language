from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import traceback

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.utils import get_color_from_hex

from noxlang import executar, verificar_sintaxe, ErroNox, __version__


BG = get_color_from_hex("#10131b")
PANEL = get_color_from_hex("#191f2b")
ACCENT = get_color_from_hex("#3978f6")
TEXT = get_color_from_hex("#e8edf7")
MUTED = get_color_from_hex("#9ba8bd")


class NoxMobile(App):
    def build(self):
        self.title = "Nox Mobile"
        self.workspace = Path(self.user_data_dir) / "projetos"
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.current_file = self.workspace / "programa.nox"

        Window.clearcolor = BG
        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        title = Label(text="[b]NOX[/b]  [color=#9ba8bd]MOBILE[/color]",
                      markup=True, color=TEXT, font_size="22sp", halign="left")
        title.bind(size=lambda w, s: setattr(w, "text_size", s))
        header.add_widget(title)
        self.file_label = Label(text="programa.nox", color=MUTED, font_size="12sp",
                                size_hint_x=0.9, halign="right")
        header.add_widget(self.file_label)
        root.add_widget(header)

        toolbar = GridLayout(cols=3, spacing=dp(6), size_hint_y=None, height=dp(94))
        for label, callback in [
            ("Novo", self.new_file), ("Abrir", self.open_file), ("Salvar", self.save_file),
            ("Executar", self.run_code), ("Verificar", self.check_code), ("Arquivos", self.show_files)
        ]:
            btn = Button(text=label, background_normal="", background_color=ACCENT if label == "Executar" else PANEL,
                         color=TEXT, font_size="14sp")
            btn.bind(on_release=callback)
            toolbar.add_widget(btn)
        root.add_widget(toolbar)

        self.editor = TextInput(
            text='mostrar("Olá, mundo!")\n\nvariavel nome = "Nox"\nmostrar("Bem-vindo à " + nome)',
            multiline=True, font_size="16sp", size_hint_y=0.68,
            background_color=get_color_from_hex("#0c1017"), foreground_color=TEXT,
            cursor_color=ACCENT, selection_color=ACCENT, padding=dp(12),
            font_name="RobotoMono"
        )
        root.add_widget(self.editor)

        console_title = Label(text="CONSOLE", color=MUTED, bold=True, font_size="12sp",
                              size_hint_y=None, height=dp(22), halign="left")
        console_title.bind(size=lambda w, s: setattr(w, "text_size", s))
        root.add_widget(console_title)
        self.console = TextInput(text="Pronto. Escreva seu código Nox e toque em Executar.",
                                 readonly=True, multiline=True, font_size="13sp",
                                 size_hint_y=0.22, background_color=PANEL,
                                 foreground_color=TEXT, cursor_color=ACCENT, padding=dp(8))
        root.add_widget(self.console)

        self.load_current()
        return root

    def notify(self, message, title="Nox Mobile"):
        Popup(title=title, content=Label(text=message), size_hint=(0.88, 0.35)).open()

    def load_current(self):
        if self.current_file.exists():
            self.editor.text = self.current_file.read_text(encoding="utf-8")
        self.update_file_label()

    def update_file_label(self):
        self.file_label.text = self.current_file.name

    def new_file(self, *_):
        self.current_file = self.workspace / "novo_programa.nox"
        self.editor.text = ""
        self.update_file_label()
        self.console.text = "Novo arquivo criado. Toque em Salvar para gravar."

    def save_file(self, *_):
        name = self.current_file.name
        self.current_file.write_text(self.editor.text, encoding="utf-8")
        self.console.text = "Arquivo salvo em:\n" + str(self.current_file)
        self.update_file_label()

    def open_file(self, *_):
        chooser = FileChooserListView(path=str(self.workspace), filters=["*.nox"], dirselect=False)
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        box.add_widget(chooser)
        actions = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        popup = Popup(title="Abrir arquivo .nox", content=box, size_hint=(0.94, 0.85))
        cancel = Button(text="Cancelar")
        select = Button(text="Abrir", background_normal="", background_color=ACCENT)
        cancel.bind(on_release=popup.dismiss)
        def choose(*_):
            if chooser.selection:
                self.current_file = Path(chooser.selection[0])
                self.load_current()
                self.console.text = "Arquivo aberto: " + self.current_file.name
                popup.dismiss()
        select.bind(on_release=choose)
        actions.add_widget(cancel)
        actions.add_widget(select)
        box.add_widget(actions)
        popup.open()

    def show_files(self, *_):
        files = sorted(self.workspace.glob("*.nox"))
        names = "\n".join(p.name for p in files) or "Nenhum arquivo .nox salvo ainda."
        self.notify("Pasta de projetos:\n" + str(self.workspace) + "\n\n" + names, "Meus projetos")

    def run_code(self, *_):
        output = StringIO()
        try:
            with redirect_stdout(output):
                executar(self.editor.text, arquivo_atual=self.current_file)
            result = output.getvalue() or "Programa executado sem saída."
            self.console.text = result
        except Exception as exc:
            self.console.text = "ERRO:\n" + str(exc)
    
    def check_code(self, *_):
        try:
            verificar_sintaxe(self.editor.text)
            self.console.text = "Sintaxe válida. Nenhum erro encontrado."
        except Exception as exc:
            self.console.text = "ERRO DE SINTAXE:\n" + str(exc)


if __name__ == "__main__":
    NoxMobile().run()
