import email

import pywintypes
from kivy.uix import popup
from kivy.uix.popup import Popup
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView

import firebase_admin
import yagmail
from google_auth_oauthlib.flow import InstalledAppFlow
from kivy.core.text import LabelBase
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivymd.theming import ThemableBehavior
from kivymd.uix.list import MDList
from firebase_admin import credentials, initialize_app, auth, firestore
from kivymd.uix.snackbar import Snackbar
from kivymd.toast import toast
from login import LoginScreen
from signup import SignUpScreen
from math import sqrt
from dashboard import DashboardScreen
from profile import ProfileScreen
import self
from jedi.inference.value import instance
from kivy.app import App
import matplotlib.pyplot as plt
import pandas as pd
from PIL.Image import Image
from kivy.core.image import Texture
from kivy.core.text import LabelBase
from kivy.properties import ObjectProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivymd.theming import ThemableBehavior
from kivymd.uix.list import MDList
from kivymd.uix.menu import MDDropdownMenu
from matplotlib import pyplot as plt
from sklearn.metrics import mean_squared_error
from statsmodels.tsa.arima_model import ARIMA
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.uix.textfield import MDTextField



import emission_tracking
Window.size = (310, 650)

cred = credentials.Certificate("C:/Users/Khim/Downloads/carbon-emissions-dde04-firebase-adminsdk-c10oz-6640b006fd.json")
initialize_app(cred)

db = firestore.client()

yag = yagmail.SMTP("wanjirumaryann86@gmail.com", "scrl smuc dvmv rlkb")

class Slope(MDApp):

    user_first_name = StringProperty("Guest")
    user_id = None
    dialog = None


    def build(self):

        screen_manager = ScreenManager()
        screen_manager.add_widget(Builder.load_file("main.kv"))
        screen_manager.add_widget(Builder.load_file("login.kv"))
        screen_manager.add_widget(Builder.load_file("signup.kv"))
        screen_manager.add_widget(Builder.load_file("dashboard.kv"))
        screen_manager.add_widget(Builder.load_file("profile.kv"))
        screen_manager.add_widget(Builder.load_file("carpooling.kv"))
        screen_manager.add_widget(Builder.load_file("literacy.kv"))
        screen_manager.add_widget(Builder.load_file("shift_to_green.kv"))
        screen_manager.add_widget(Builder.load_file("emission_tracking.kv"))

        return screen_manager

    def handle_menu_item(self, item):
        if item == "shift_to_green":
            # Switch to the "shift_to_green" screen
            self.root.current = "shift_to_green"
        if item == "emission_tracking":
            self.root.current = "emission_tracking"

    def on_login_success(self, user_id):
        self.user_id = user_id
        self.root.current = "dashboard"

    def show_forgot_password_dialog(self):
        # Create a dialog
        self.dialog = MDDialog(
            title="Forgot Password",
            type="custom",
            content_cls=MDTextField(
                line_color_focus=(0, 0, 1, 1),
                hint_text_color=(0, 0, 1, 1)
            ),
            buttons=[
                MDFlatButton(
                    text="CANCEL", on_release=self.dismiss_dialog,
                    theme_text_color="Custom", text_color=(0, 0, 1, 1)

                ),
                MDFlatButton(
                    text="RESET PASSWORD", on_release=self.reset_password_button,
                    theme_text_color="Custom", text_color=(0, 0, 1, 1)
                ),
            ],
        )

        # Open the dialog
        self.dialog.open()

    def send_password_reset_email(self, email, reset_link):
        try:
            # Send the password reset email using yagmail
            subject = "Password Reset"
            body = f"Click the following link to reset your password: {reset_link}"
            yag.send(email, subject, body)

            toast("Password reset email sent successfully. Check your inbox.")
        except Exception as e:
            print({str(e)})
            toast(f"Failed to send password reset email: {str(e)}")

    def reset_password_button(self, *args):
        try:
            # Get the email from the dialog's content_cls
            email = self.dialog.content_cls.text
            print(f"Email to reset: {email}")

            # Generate the password reset link
            reset_link = auth.generate_password_reset_link(email)

            # Send the password reset email
            self.send_password_reset_email(email, reset_link)
        except Exception as e:
            print({str(e)})
            toast(f"Failed to send password reset email: {str(e)}")

    def reset_password(self, *args):
        try:
            # Get the email from the dialog's content_cls
            email = self.dialog.content_cls.text
            print(f"Email to reset: {email}")
            self.send_password_reset_email(email)
        except Exception as e:
            print({str(e)})
            toast(f"Failed to send password reset email: {str(e)}")

    def dismiss_dialog(self, *args):
        # Dismiss the dialog
        if hasattr(self, 'dialog') and self.dialog:
            self.dialog.dismiss()

    def update_password(user_id, new_password):
        try:
            auth.update_user(user_id, password=new_password)
            toast("Password updated successfully.")
        except Exception as e:
            toast(f"Failed to update password: {str(e)}")

    def sign_in_with_google(self):
        try:
            # Set up the Google OAuth flow
            flow = InstalledAppFlow.from_client_secrets_file(
                'C:/Users/Khim/Downloads/client_secret_878066291140-v7qbd81hsuqj0r7rgkn2qh1hbgsd095j.apps.googleusercontent.com.json',  # Replace with the path to your client secrets JSON file
                ['https://www.googleapis.com/auth/userinfo.email', 'https://www.googleapis.com/auth/userinfo.profile']
            )
            credentials = flow.run_local_server(port=0)

            # Sign in to Firebase using the Google OAuth credentials
            user = auth.sign_in_with_google(credentials.to_json())

            # After successful sign-in, transition to the dashboard or perform other actions
            self.root.current = "dashboard"

        except Exception as e:
            # Handle errors or display appropriate messages
            Snackbar(text=f"Google Sign-In failed: {str(e)}").open()

    def change_screen(self, screen_name):
        self.root.current = screen_name

    def toggle_edit(self, text_field):
        text_field.readonly = not text_field.readonly

    def save_changes(self):
        my_box_layout = self.root.ids.my_box_layout
        user_id = self.user_id

        if user_id:
            # Retrieve the new data from the text field
            new_name = my_box_layout.ids.name_textfield.text

            # Update the user data in Firestore
            self.update_user_data(user_id, {"firstname": new_name})
        else:
            # Handle the case where user_id is not available
            print("User ID is not available. Cannot save changes.")


    def update_user_data(self, user_id, new_data):
        # Replace 'users' with the name of your Firestore collection
        doc_ref = firestore.client().collection("users").document(user_id)

        # Update the user's data
        doc_ref.update(new_data)

    def change_profile_picture(self, touch, *args):
        print("Change profile picture!")

        # Open file explorer here or trigger the file selection process
        self.open_file_explorer()

    def open_file_explorer(self):
        # Print a message to verify that the method is called
        print("Open file explorer!")

        # Create a FileChooser
        file_chooser = FileChooserListView()

        # Create a Popup with the FileChooser
        popup = Popup(title="Select Profile Picture", content=file_chooser, size_hint=(0.9, 0.9))

        # Add a button to close the Popup
        close_button = Button(text="Close", size_hint_y=None, height=50)
        close_button.bind(on_release=popup.dismiss)
        file_chooser.add_widget(close_button)

        # Add a button to select the chosen file
        select_button = Button(text="Select", size_hint_y=None, height=50)
        select_button.bind(
            on_release=lambda instance: self.set_profile_picture(file_chooser.path, file_chooser.selection))
        file_chooser.add_widget(select_button)

        # Open the Popup
        popup.open()

    def set_profile_picture(self, path, filename):
        try:
            if filename:
                # Assuming you have an Image widget with id 'profile_image'
                self.ids.profile_image.source = filename[0]

            # Close the Popup
            popup = self.ids.file_chooser_popup
            popup.close()
        except pywintypes.error as e:
            print(f"Error accessing file: {e}")

if __name__ == "__main__":
    LabelBase.register(name="MPoppins", fn_regular="C:\\Users\\Khim\\PycharmProjects\\Carbon_Emissions\\fonts\\Poppins-Medium.ttf")
    LabelBase.register(name="MSemiBold", fn_regular="C:\\Users\\Khim\\PycharmProjects\\Carbon_Emissions\\fonts\\Poppins-SemiBold.ttf")
    LabelBase.register(name="BPoppins", fn_regular="C:\\Users\\Khim\\PycharmProjects\\Carbon_Emissions\\fonts\\Poppins-Bold.ttf")

    Slope().run()
