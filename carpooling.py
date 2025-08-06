import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
import pandas as pd

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner

from kivy.clock import Clock
from kivy.properties import ObjectProperty

# Set your MySQL connection details
mysql_host = 'localhost'
mysql_database = 'carpooling'
mysql_user = 'root'
mysql_password = 'Billy39016716...'  # Replace with your actual MySQL password

# Set your Africa's Talking credentials
africastalking_username = "Cloudpioneer"
africastalking_api_key = "68f29b7d54fbf73337d5f500bc99a7c9e62c112914ca0fa71c1a02bfacedb662"
africastalking_phone_number = "+254759814390"


# Function to create a MySQL connection
def create_connection():
    connection = None
    try:
        connection = mysql.connector.connect(
            host="localhost",
            database="carpooling",
            user="root",
            password="Billy39016716..."
        )
    except Error as e:
        print(f"Error: {e}")
    return connection


# Function to close the MySQL connection
def close_connection(connection):
    if connection.is_connected():
        connection.close()


# Function to create the 'rides' table
def create_rides_table(connection):
    try:
        cursor = connection.cursor()
        create_table_query = """
        CREATE TABLE IF NOT EXISTS rides (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            origin VARCHAR(255) NOT NULL,
            destination VARCHAR(255) NOT NULL,
            available_seats INT NOT NULL,
            phone_number VARCHAR(20),
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_table_query)
    except mysql.connector.Error as e:
        print(f"Error: {e}")


# Function to check if a ride is available
def is_ride_available(ride_timestamp):
    expiration_time = ride_timestamp + timedelta(days=1)
    current_time = datetime.now()
    return expiration_time > current_time


# ... (your existing code)

class CarpoolingApp(App):
    def build(self):
        self.title = "Carpooling - AI-powered Carpooling System"
        return CarpoolingScreen()


class CarpoolingScreen(BoxLayout):
    name_input = ObjectProperty()
    origin_input = ObjectProperty()
    destination_input = ObjectProperty()
    seats_input = ObjectProperty()
    phone_number_input = ObjectProperty()
    rides_table = ObjectProperty()

    def __init__(self, **kwargs):
        super(CarpoolingScreen, self).__init__(**kwargs)
        self.connection = create_connection()
        create_rides_table(self.connection)
        self.populate_rides_table()
        Clock.schedule_interval(self.check_for_sms_replies, 10)  # Check for SMS replies every 10 seconds

    def populate_rides_table(self):
        rides_query = "SELECT * FROM rides"
        cursor = self.connection.cursor()
        cursor.execute(rides_query)
        rides = cursor.fetchall()

        rides_df = pd.DataFrame(rides,
                                columns=["ID", "Name", "Origin", "Destination", "Available Seats", "Phone Number",
                                         "Timestamp"])
        rides_df = rides_df[rides_df["Timestamp"].apply(is_ride_available)]

        self.rides_table.clear_widgets()
        header = TableHeader(cols=7, size_hint=(None, None), size=(self.width, 30))
        header.add_widget(Label(text="ID", size_hint_x=0.1))
        header.add_widget(Label(text="Name", size_hint_x=0.2))
        header.add_widget(Label(text="Origin", size_hint_x=0.2))
        header.add_widget(Label(text="Destination", size_hint_x=0.2))
        header.add_widget(Label(text="Available Seats", size_hint_x=0.15))
        header.add_widget(Label(text="Phone Number", size_hint_x=0.15))
        header.add_widget(Label(text="Timestamp", size_hint_x=0.15))
        self.rides_table.add_widget(header)

        for ride in rides_df.itertuples(index=False):
            row = BoxLayout(size_hint=(None, None), size=(self.width, 30))
            row.add_widget(Label(text=str(ride[0]), size_hint_x=0.1))
            row.add_widget(Label(text=ride[1], size_hint_x=0.2))
            row.add_widget(Label(text=ride[2], size_hint_x=0.2))
            row.add_widget(Label(text=ride[3], size_hint_x=0.2))
            row.add_widget(Label(text=str(ride[4]), size_hint_x=0.15))
            row.add_widget(Label(text=ride[5], size_hint_x=0.15))
            row.add_widget(Label(text=str(ride[6]), size_hint_x=0.15))
            self.rides_table.add_widget(row)

    def add_ride(self):
        name = self.name_input.text
        origin = self.origin_input.text
        destination = self.destination_input.text
        seats = int(self.seats_input.text)
        phone_number = self.phone_number_input.text

        if name and origin and destination and seats > 0 and phone_number:
            add_ride_query = """
            INSERT INTO rides (name, origin, destination, available_seats, phone_number)
            VALUES (%s, %s, %s, %s, %s)
            """
            cursor = self.connection.cursor()
            cursor.execute(add_ride_query, (name, origin, destination, seats, phone_number))
            self.connection.commit()
            self.name_input.text = ''
            self.origin_input.text = ''
            self.destination_input.text = ''
            self.seats_input.text = ''
            self.phone_number_input.text = ''
            self.populate_rides_table()
        else:
            print("Invalid input.")

    def check_for_sms_replies(self, _):
        # Function to check for SMS replies and update the available seats accordingly
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM rides WHERE available_seats > 0")
            rides = cursor.fetchall()
            for ride in rides:
                ride_id = ride[0]
                new_seats = ride[4]
                cursor.execute(f"SELECT * FROM sms_replies WHERE ride_id = {ride_id}")
                replies = cursor.fetchall()
                for reply in replies:
                    new_seats -= reply[3]
                    cursor.execute(f"DELETE FROM sms_replies WHERE id = {reply[0]}")
                cursor.execute(f"UPDATE rides SET available_seats = {new_seats} WHERE id = {ride_id}")
            self.connection.commit()
            self.populate_rides_table()
        except mysql.connector.Error as e:
            print(f"Error: {e}")


class CarpoolingAdminApp(App):
    def build(self):
        self.title = "Carpooling Admin - AI-powered Carpooling System"
        return CarpoolingAdminScreen()


class CarpoolingAdminScreen(BoxLayout):
    reply_input = ObjectProperty()
    replies_table = ObjectProperty()

    def __init__(self, **kwargs):
        super(CarpoolingAdminScreen, self).__init__(**kwargs)
        self.connection = create_connection()
        Clock.schedule_interval(self.check_for_sms, 10)  # Check for incoming SMS every 10 seconds

    def check_for_sms(self, _):
        # Function to check for incoming SMS and display them in the admin app
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM sms")
            sms = cursor.fetchall()

            self.replies_table.clear_widgets()
            header = TableHeader(cols=4, size_hint=(None, None), size=(self.width, 30))
            header.add_widget(Label(text="ID", size_hint_x=0.1))
            header.add_widget(Label(text="Sender", size_hint_x=0.2))
            header.add_widget(Label(text="Message", size_hint_x=0.45))
            header.add_widget(Label(text="Timestamp", size_hint_x=0.25))
            self.replies_table.add_widget(header)

            for message in sms:
                row = BoxLayout(size_hint=(None, None), size=(self.width, 30))
                row.add_widget(Label(text=str(message[0]), size_hint_x=0.1))
                row.add_widget(Label(text=message[1], size_hint_x=0.2))
                row.add_widget(Label(text=message[2], size_hint_x=0.45))
                row.add_widget(Label(text=str(message[3]), size_hint_x=0.25))
                self.replies_table.add_widget(row)
        except mysql.connector.Error as e:
            print(f"Error: {e}")

    def send_reply(self):
        reply_message = self.reply_input.text
        if reply_message:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM sms")
            sms = cursor.fetchall()
            if sms:
                reply_to = sms[0][1]
                reply_query = f"INSERT INTO sms_replies (message, ride_id) VALUES ('{reply_message}', {sms[0][4]})"
                cursor.execute(reply_query)
                self.connection.commit()
                self.reply_input.text = ''
                self.check_for_sms(None)
                send_sms(reply_to, reply_message)
        else:
            print("Invalid reply.")


    def send_sms(phone_number, message):
        # Function to send an SMS using Africa's Talking API
        from africastalking.AfricasTalkingGateway import AfricasTalkingGateway

        gateway = AfricasTalkingGateway(africastalking_username, africastalking_api_key)
        gateway.sendMessage(phone_number, message)

    if __name__ == '__main__':
        CarpoolingApp().run()
