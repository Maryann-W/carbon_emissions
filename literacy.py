from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.lang import Builder

Window.size = (300, 600)

class LiteracyApp(App):
    def build(self):
        self.layout = GridLayout(cols=1, padding=10, spacing=10)
        self.layout.add_widget(Label(text="Welcome to Carbon Literacy! Here are the consequences of climate change:"))

        # List all consequences here
        consequences = ["Health Impacts", "Economic Losses", "Social and Economic Challenges",
                         "Biodiversity Loss", "Displacement and Migration", "Shifting Weather Patterns"]
        for i in consequences:
            self.layout.add_widget(Label(text=i))

        return self.layout

if __name__ == '__main__':
    LiteracyApp().run()