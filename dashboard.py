from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty
from kivymd.uix.navigationdrawer import MDNavigationDrawer
# Import Firebase related modules
from firebase_admin import credentials, firestore, initialize_app


class DashboardScreen(Screen):
    def __init__(self, **kwargs):
        super(DashboardScreen, self).__init__(**kwargs)

    user_first_name = StringProperty("Guest")
    user_email = StringProperty("")

    def on_enter(self, *args):
        app = MDApp.get_running_app()
        user_id = app.user_id

        if user_id:
            # Fetch the user's data from Firestore
            user_data = self.fetch_user_data(user_id)
            # Assuming user_data is a dictionary
            self.user_first_name = user_data.get("firstname") if user_data and "firstname" in user_data else "Guest"
            self.user_email = user_data.get("email") if user_data and "email" in user_data else ""
        else:
            self.user_first_name = "Guest"
            self.user_email = ""

    def fetch_user_data(self, user_id):
        # Replace 'users' with the name of your Firestore collection
        doc_ref = firestore.client().collection("users").document(user_id)

        # Get the user's data
        user_data = doc_ref.get().to_dict()

        return user_data


class DashboardApp(MDApp):
    def build(self):
        Builder.load_file("dashboard.kv")
        return DashboardScreen()


if __name__ == "__main__":
    DashboardApp().run()
