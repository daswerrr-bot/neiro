import threading
import requests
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


class GeminiChatApp(App):
    def build(self):
        self.history = []
        self.model = "gemini-2.5-flash"

        root = BoxLayout(orientation="vertical", padding=[dp(12), dp(38), dp(12), dp(42)], spacing=dp(10))

        top_bar = BoxLayout(size_hint_y=None, height=dp(48), spacing=8)
        self.api_input = TextInput(
            hint_text="Вставь API-ключ сюда",
            password=True,
            multiline=False, font_size=dp(14),
        )
        clear_btn = Button(text="Очистить", size_hint_x=None, width=110)
        clear_btn.bind(on_press=self.clear_chat)
        top_bar.add_widget(self.api_input)
        top_bar.add_widget(clear_btn)
        root.add_widget(top_bar)

        self.scroll = ScrollView()
        self.chat_label = Label(
            text="Привет! Вставь ключ сверху и напиши вопрос.\n",
            size_hint_y=None,
            halign="left",
            valign="top",
            markup=True,
        )
        self.chat_label.bind(
            width=lambda instance, value: setattr(instance, "text_size", (value - 20, None)),
            texture_size=lambda instance, value: setattr(instance, "height", value[1] + 20),
        )
        self.scroll.add_widget(self.chat_label)
        root.add_widget(self.scroll)

        bottom_bar = BoxLayout(size_hint_y=None, height=dp(56), spacing=8)
        self.msg_input = TextInput(hint_text="Напиши сообщение...", multiline=True, font_size=dp(14))
        self.send_btn = Button(text="Отправить", size_hint_x=0.35, font_size=dp(14))
        self.send_btn.bind(on_press=self.on_send)
        bottom_bar.add_widget(self.msg_input)
        bottom_bar.add_widget(self.send_btn)
        root.add_widget(bottom_bar)

        return root

    def append_message(self, sender, text):
        self.chat_label.text += f"\n[b]{sender}:[/b]\n{text}\n"
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.1)

    def clear_chat(self, instance):
        self.history = []
        self.chat_label.text = "Чат очищен.\n"

    def on_send(self, instance):
        api_key = self.api_input.text.strip()
        user_text = self.msg_input.text.strip()

        if not api_key:
            self.append_message("Система", "Сначала вставь API-ключ в верхнее поле!")
            return
        if not user_text:
            return

        self.msg_input.text = ""
        self.send_btn.disabled = True
        self.append_message("Вы", user_text)

        self.history.append({"role": "user", "parts": [{"text": user_text}]})
        threading.Thread(target=self.request_gemini, args=(api_key,), daemon=True).start()

    def request_gemini(self, api_key):
        url = f"https://googleapis.com{self.model}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }
        payload = {"contents": self.history}

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            data = response.json()

            if response.status_code == 200:
                reply = data["candidates"][0]["content"]["parts"][0]["text"]
                self.history.append({"role": "model", "parts": [{"text": reply}]})
            else:
                error_msg = data.get("error", {}).get("message", response.text)
                reply = f"Ошибка ({response.status_code}): {error_msg}"
                self.history.pop()
        except Exception as e:
            reply = f"Ошибка сети (проверь VPN): {e}"
            self.history.pop()

        Clock.schedule_once(lambda dt: self.finish_response(reply), 0)

    def finish_response(self, reply):
        self.append_message("ИИ", reply)
        self.send_btn.disabled = False


if __name__ == "__main__":
    GeminiChatApp().run()
