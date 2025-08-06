import firebase_admin
import yagmail
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.textinput import TextInput
from kivymd.app import MDApp
from kivy.lang import Builder
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from kivy.uix.boxlayout import BoxLayout
from firebase_admin import auth, firestore
from firebase_admin import credentials
from kivymd.toast import toast
import requests
from password_utils import hash_password, verify_password
from google_auth_oauthlib.flow import InstalledAppFlow



yag = yagmail.SMTP("wanjirumaryann86@gmail.com", "scrl smuc dvmv rlkb")
class LoginScreen(Screen):
    def login_with_firebase(self):
        email = self.ids.email_input.text
        password = self.ids.password_input.text

        if not email or not password:
            toast("Please enter both email and password.")
            return

        print("Before Firebase initialization in login.py")

        try:
            # Get user by email (assuming the username is an email)
            user = auth.get_user_by_email(email)

            # Fetch the hashed password from Firestore
            user_id = user.uid

            user_data = firestore.client().collection("users").document(user_id).get().to_dict()
            stored_hashed_password = user_data.get("password")

            # Verify the entered password against the stored hashed password
            if verify_password(password, stored_hashed_password):
                toast("Login successful!")

                app = MDApp.get_running_app()
                app.on_login_success(user_id)

                # You can add your logic here, for example, transition to another screen
                self.manager.transition.direction = 'left'
                self.manager.current = "dashboard"
            else:
                toast("Login failed: Invalid password.")


        except auth.UserNotFoundError:

            toast("User not found. Please register first.")

        except Exception as e:

            # Handle other authentication errors

            error_message = str(e)

            toast(f"Login failed: {error_message}")

    def sign_in_with_google(self):
        try:
            # Set up the Google OAuth flow
            flow = InstalledAppFlow.from_client_secrets_file(
                'C:/Users/Khim/Downloads/client_secret_878066291140-v7qbd81hsuqj0r7rgkn2qh1hbgsd095j.apps.googleusercontent.com.json',
                ['https://www.googleapis.com/auth/userinfo.email', 'https://www.googleapis.com/auth/userinfo.profile']
            )
            credentials = flow.run_local_server(port=0)

            # Sign in to Firebase using the Google OAuth credentials
            user = auth.sign_in_with_google(credentials.to_json())

            # After successful sign-in, transition to the dashboard or perform other actions
            self.manager.transition.direction = 'left'
            self.manager.current = "dashboard"

        except Exception as e:
            # Handle errors or display appropriate messages
            print({str(e)})
            toast(text=f"Google Sign-In failed: {str(e)}").open()

    def show_forgot_password_dialog(self):
        popup = ForgotPasswordPopup(callback=self.reset_password)
        popup.open()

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

    def reset_password(self, email):
        try:
            # Generate the password reset link
            reset_link = auth.generate_password_reset_link(email)

            # Send the password reset email
            self.send_password_reset_email(email, reset_link)
        except Exception as e:
            print({str(e)})
            toast(f"Failed to send password reset email: {str(e)}")

    def update_password(user_id, new_password):
        try:
            auth.update_user(user_id, password=new_password)
            toast("Password updated successfully.")
        except Exception as e:
            toast(f"Failed to update password: {str(e)}")

class ForgotPasswordPopup(Popup):
        def __init__(self, callback, **kwargs):
            super(ForgotPasswordPopup, self).__init__(**kwargs)
            self.callback = callback
            self.title = "Forgot Password"

            layout = BoxLayout(orientation="vertical", padding=10)
            self.email_input_popup = TextInput(hint_text="Enter your email", multiline=False)
            layout.add_widget(self.email_input_popup)

            buttons_layout = BoxLayout(spacing=10)
            buttons_layout.add_widget(Button(text="Cancel", on_release=self.dismiss))
            buttons_layout.add_widget(Button(text="Reset Password", on_release=self.reset_password_button))

            layout.add_widget(buttons_layout)

            self.content = layout

        def reset_password_button(self, *args):
            email = self.email_input_popup.text.strip()
            if email:
                self.callback(email)
                self.dismiss()
            else:
                toast("Please enter a valid email address.")

class LoginApp(MDApp):
    def build(self):
        return Builder.load_file("login.kv")

if __name__ == "__main__":
    LoginApp().run()
