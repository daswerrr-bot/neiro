import threading
import requests
import urllib.parse
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

Window.softinput_mode = "below_target"

class FreeChatApp(App):
    def build(self):
        self.history = []

        root = BoxLayout(
            orientation="vertical",
            padding=[dp(12), dp(38), dp(12), dp(42)],
            spacing=dp(10),
        )

        top_bar = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        title_lbl = Label(
            text="[b]Нейросеть (Free)[/b]",
            markup=True,
            font_size=dp(18),
            size_hint_x=0.65,
        )
        clear_btn = Button(
            text="Очистить",
            font_size=dp(14),
            size_hint_x=0.35,
        )
        clear_btn.bind(on_press=self.on_clear)
        top_bar.add_widget(title_lbl)
        top_bar.add_widget(clear_btn)
        root.add_widget(top_bar)

        self.scroll = ScrollView()
        self.chat_label = Label(
            text="Чат готов. Введите сообщение ниже.\n",
            size_hint_y=None,
            halign="left",
            valign="top",
            markup=True,
            font_size=dp(16),
        )
        self.chat_label.bind(
            width=lambda instance, value: setattr(instance, "text_size", (value - dp(20), None)),
            texture_size=lambda instance, value: setattr(instance, "height", value[1] + dp(20)),
        )
        self.scroll.add_widget(self.chat_label)
        root.add_widget(self.scroll)

        bottom_bar = BoxLayout(size_hint_y=None, height=dp(56), spacing=dp(8))
        self.msg_input = TextInput(
            hint_text="Напиши сообщение...",
            multiline=True,
            font_size=dp(14),
            size_hint_x=0.65,
        )
        self.send_btn = Button(
            text="Отправить",
            font_size=dp(14),
            size_hint_x=0.35,
        )
        self.send_btn.bind(on_press=self.on_send)
        bottom_bar.add_widget(self.msg_input)
        bottom_bar.add_widget(self.send_btn)
        root.add_widget(bottom_bar)

        return root

    def append_message(self, sender, text):
        self.chat_label.text += f"\n[b]{sender}:[/b]\n{text}\n"
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.1)

    def on_clear(self, instance):
        self.history = []
        self.chat_label.text = "Чат очищен.\n"

    def on_send(self, instance):
        user_text = self.msg_input.text.strip()
        if not user_text:
            return

        self.msg_input.text = ""
        self.send_btn.disabled = True
        self.append_message("Вы", user_text)
        self.history.append({"role": "user", "content": user_text})

        threading.Thread(target=self.ask_ai, daemon=True).start()

    def ask_ai(self):
        url = "https://text.pollinations.ai/openai"
        payload = {
            "model": "openai",
            "messages": self.history+-10],
        }
        try:
            response = requests.post(url, json=payload, timeout=45)
            if response.status_code == 200:
                data = response.json()
                reply = data["choices"][0]["message"]["content"]
                self.history.append({"role": "assistant", "content": reply})
            else:
                reply = f"Запрос прошел с трудом (код {response.status_code}). Попробуйте ещё раз."
                self.history.pop()
        except Exception as e:
            reply = f"Ошибка Сети: "e # vpn needed or network error
            reply = f"Ошибка Сети: { e }"
            self.history.pop()

        Clock.schedule_once(lambda dt: self.finish_response(reply), 0)

    def finish_response(self, reply):
        self.send_btn.disabled = False
        self.append_message("ИИ", reply)

if __name__ == "__main__":
    FreeChatApp().run()
