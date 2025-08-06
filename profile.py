import pywintypes
from kivy.properties import StringProperty
from kivy.uix import popup
from kivy.uix.popup import Popup
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView

from kivy.uix.textinput import TextInput
from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from firebase_admin import credentials, firestore, initialize_app, db

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivymd.uix.button import MDIconButton, MDRaisedButton
from kivymd.uix.textfield import MDTextField
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivymd.uix.card import MDCard

class ProfileScreen(Screen):
    def toggle_edit(self, text_field):
        text_field.readonly = not text_field.readonly


    def on_enter(self, *args):
        app = MDApp.get_running_app()
        user_id = app.user_id

        if user_id:
            # Fetch the user's data from Firestore
            user_data = self.fetch_user_data(user_id)
            # Assuming user_data is a dictionary
            self.ids.name_textfield.text = user_data.get("firstname") if user_data and "firstname" in user_data else "Guest"
            self.ids.username_textfield.text = user_data.get("username") if user_data and "username" in user_data else "Guest"
            self.ids.email_textfield.text = user_data.get("email") if user_data and "email" in user_data else "Guest"


    def fetch_user_data(self, user_id):
        # Replace 'users' with the name of your Firestore collection
        doc_ref = firestore.client().collection("users").document(user_id)

        # Get the user's data
        user_data = doc_ref.get().to_dict()

        return user_data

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

    def on_touch_down(self, touch):
        print("Touch detected!")
        return super(ProfileScreen, self).on_touch_down(touch)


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


class CustomTextInput(TextInput):
    pass

class ProfileApp(MDApp):
    def build(self):
        return Builder.load_file("profile.kv")

if __name__ == "__main__":
    ProfileApp().run()
