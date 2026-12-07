import json
import math
import os
import random
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

# Файл памяти будет храниться рядом с приложением
MEMORY_FILE = "ai_memory.json"

class NeuralNet:
    def __init__(self):
        if os.path.exists(MEMORY_FILE):
            self.load()
        else:
            # Создаем новую "чистую" сеть (2 входа -> 2 скрытых -> 1 выход)
            self.hw = [[random.uniform(-1, 1) for _ in range(2)] for _ in range(2)]
            self.hb = [0.0, 0.0]
            self.ow = [random.uniform(-1, 1) for _ in range(2)]
            self.ob = 0.0
            self.save()

    def sigmoid(self, x):
        # Защита от переполнения при больших числах
        x = max(-500, min(500, x))
        return 1.0 / (1.0 + math.exp(-x))

    def predict(self, inputs):
        # Прямой проход на чистом Python
        self.h_out = [
            self.sigmoid(inputs[0]*self.hw[0][j] + inputs[1]*self.hw[1][j] + self.hb[j])
            for j in range(2)
        ]
        out = self.sigmoid(self.h_out[0]*self.ow[0] + self.h_out[1]*self.ow[1] + self.ob)
        return out

    def train_step(self, inputs, target, lr=0.5):
        # Один шаг обучения (обратное распространение ошибки)
        out = self.predict(inputs)
        error = target - out
        d_out = error * out * (1.0 - out)

        d_hidden = [
            d_out * self.ow[j] * self.h_out[j] * (1.0 - self.h_out[j])
            for j in range(2)
        ]

        # Обновляем веса и смещения
        for j in range(2):
            self.ow[j] += self.h_out[j] * d_out * lr
            for i in range(2):
                self.hw[i][j] += inputs[i] * d_hidden[j] * lr
            self.hb[j] += d_hidden[j] * lr
        self.ob += d_out * lr

    def save(self):
        data = {"hw": self.hw, "hb": self.hb, "ow": self.ow, "ob": self.ob}
        with open(MEMORY_FILE, "w") as f:
            json.dump(data, f)

    def load(self):
        with open(MEMORY_FILE, "r") as f:
            data = json.load(f)
        self.hw, self.hb, self.ow, self.ob = data["hw"], data["hb"], data["ow"], data["ob"]


class AIApp(App):
    def build(self):
        self.net = NeuralNet()
        layout = BoxLayout(orientation="vertical", padding=20, spacing=15)

        self.status = Label(text="ИИ готов! Введите 2 числа (например: 1 и 0)", font_size="18sp")
        layout.add_widget(self.status)

        self.in1 = TextInput(hint_text="Вход 1 (0 или 1)", multiline=False, font_size="20sp")
        self.in2 = TextInput(hint_text="Вход 2 (0 или 1)", multiline=False, font_size="20sp")
        self.target_in = TextInput(hint_text="Правильный ответ (для обучения)", multiline=False, font_size="20sp")
        
        layout.add_widget(self.in1)
        layout.add_widget(self.in2)
        layout.add_widget(self.target_in)

        btn_ask = Button(text="Спросить ИИ", font_size="20sp", background_color=(0.2, 0.6, 1, 1))
        btn_ask.bind(on_press=self.on_ask)
        layout.add_widget(btn_ask)

        btn_train = Button(text="Обучить на этом примере (1000 шагов)", font_size="18sp", background_color=(0.2, 0.8, 0.4, 1))
        btn_train.bind(on_press=self.on_train)
        layout.add_widget(btn_train)

        return layout

    def on_ask(self, instance):
        try:
            x = [float(self.in1.text), float(self.in2.text)]
            res = self.net.predict(x)
            self.status.text = f"Ответ ИИ: {res:.4f} (Округленно: {round(res)})"
        except ValueError:
            self.status.text = "Ошибка: введите числа в поля Вход 1 и Вход 2"

    def on_train(self, instance):
        try:
            x = [float(self.in1.text), float(self.in2.text)]
            t = float(self.target_in.text)
            for _ in range(1000):
                self.net.train_step(x, t)
            self.net.save()
            self.status.text = "Обучено и сохранено в память телефона!"
        except ValueError:
            self.status.text = "Ошибка: заполните все 3 поля числами"

if __name__ == "__main__":
    AIApp().run()
