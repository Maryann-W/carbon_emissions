import firebase_admin
from google.auth.exceptions import TransportError
from kivymd.material_resources import dp

import signup as signup
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.app import MDApp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from firebase_admin import credentials, initialize_app, firestore, auth
from kivymd.toast import toast
from password_utils import hash_password

class SignUpScreen(Screen):
    def __init__(self, **kwargs):
        super(SignUpScreen, self).__init__(**kwargs)

    def username_exists(self, username):
        # Reference to Firestore collection "users"
        users_ref = firestore.client().collection("users")

        # Check if a document with the given username exists
        query = users_ref.where("username", "==", username).limit(1).get()

        return len(query) > 0

    def register_with_firebase(self):
        firstname = self.ids.first_name_input.text
        lastname = self.ids.last_name_input.text
        username = self.ids.username_input.text
        email = self.ids.email_input.text
        password = self.ids.password_input.text
        confirmpassword = self.ids.confirmpassword_input.text

        # Check if any of the required fields is empty
        if not all([firstname, lastname, username, email, password, confirmpassword]):
            # Display a toast if any field is empty
            toast("All fields are required.")
            return

        # Check if password and confirm password match
        if password != confirmpassword:
            toast("Passwords do not match.")
            return

        # Check if password has at least 6 characters
        if len(password) < 6:
            toast("Password must have at least 6 characters.")
            return

        # Check if the username already exists
        if self.username_exists(username):
            toast("Username already exists. Please choose a different username.")
            return

        try:
            # Firebase registration logic here
            user = auth.create_user(email=email, password=password)

            # Get the UID of the newly created user
            user_id = user.uid

            # After successful registration, add user data to Firestore
            user_data = {
                "firstname": firstname,
                "lastname": lastname,
                "username": username,
                "email": email,
                "password": hash_password(password),
            }

            # Reference to Firestore collection "users"
            users_ref = firestore.client().collection("users")

            # Add user data to Firestore
            users_ref.document(user_id).set(user_data)

            # Display success toast
            toast("Registration successful!")

            # Navigate to the login screen
            self.manager.current = "login"

        except auth.EmailAlreadyExistsError:
            # Handle the case where the email is already registered
            toast("Email is already registered!")


        except TransportError:

            # Handle network errors

            toast("Network error!")

        except Exception as e:
            # Handle other registration errors
            print(f"Registration failed: {e}")
            # Display error toast
            toast(f"Registration failed!")

class SignUpApp(MDApp):
    def build(self):
        return Builder.load_file(signup.kv)

if __name__ == "__main__":
    SignUpApp().run()
