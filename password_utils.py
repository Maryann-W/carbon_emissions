# password_utils.py
from passlib.hash import pbkdf2_sha256

def hash_password(password):
    # Hash the password using a secure hashing algorithm like PBKDF2
    return pbkdf2_sha256.hash(password)

def verify_password(entered_password, stored_hashed_password):
    # Verify the entered password against the stored hashed password
    return pbkdf2_sha256.verify(entered_password, stored_hashed_password)
