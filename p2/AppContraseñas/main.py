from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from password_store import load_passwords, save_password, get_decrypted_passwords
from crypto_utils import check_master_password
from kivy.uix.label import Label

class LoginScreen(Screen):
    def verify_password(self):
        if check_master_password(self.ids.master_input.text):
            self.manager.current = "home"

class HomeScreen(Screen):
    def on_enter(self):
        self.refresh_passwords()

    def refresh_passwords(self):
        self.ids.passwords_box.clear_widgets()
        for entry in get_decrypted_passwords():
            row = BoxLayout(orientation="horizontal", size_hint_y=None, height=30)
            row.add_widget(Label(text=entry["service"], color=(0, 0, 0, 1)))
            row.add_widget(Label(text=entry["username"], color=(0, 0, 0, 1)))
            row.add_widget(Label(text=entry["password"], color=(0, 0, 0, 1)))
            self.ids.passwords_box.add_widget(row)

class AddScreen(Screen):
    def save(self):
        service = self.ids.service_input.text
        username = self.ids.username_input.text
        password = self.ids.password_input.text
        save_password(service, username, password)
        self.manager.current = "home"

class PasswordApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(AddScreen(name="add"))
        return sm

if __name__ == "__main__":
    PasswordApp().run()
