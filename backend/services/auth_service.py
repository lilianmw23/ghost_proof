import os
from typing import Dict, Optional

class AuthService:
    def __init__(self):
        # Initialize Firebase Admin SDK
        try:
            import firebase_admin
            from firebase_admin import credentials, auth
            from firebase_admin import firestore
            
            # Try to get credentials from environment
            cred_path = os.getenv("FIREBASE_CREDENTIALS_PATH")
            if cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
            else:
                # Use default credentials (for development)
                firebase_admin.initialize_app()
            
            self.db = firestore.client()
            self.auth = auth
            self.initialized = True
            print("Firebase Auth initialized successfully")
        except ImportError as e:
            print(f"Firebase not available: {e}")
            self.initialized = False
        except Exception as e:
            print(f"Firebase initialization failed: {e}")
            self.initialized = False
    
    async def verify_token(self, id_token: str) -> Optional[Dict]:
        """
        Verify Firebase ID token and return user info
        """
        if not self.initialized:
            return None
        
        try:
            decoded_token = self.auth.verify_id_token(id_token)
            return {
                "uid": decoded_token["uid"],
                "email": decoded_token.get("email"),
                "name": decoded_token.get("name"),
                "email_verified": decoded_token.get("email_verified", False)
            }
        except Exception as e:
            print(f"Token verification failed: {e}")
            return None
    
    async def get_user_by_uid(self, uid: str) -> Optional[Dict]:
        """
        Get user data from Firestore
        """
        if not self.initialized:
            return None
        
        try:
            user_doc = self.db.collection("users").document(uid).get()
            if user_doc.exists:
                return user_doc.to_dict()
            return None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    async def create_user(self, uid: str, user_data: Dict) -> bool:
        """
        Create new user in Firestore
        """
        if not self.initialized:
            return False
        
        try:
            self.db.collection("users").document(uid).set(user_data)
            return True
        except Exception as e:
            print(f"Error creating user: {e}")
            return False
    
    async def update_user(self, uid: str, user_data: Dict) -> bool:
        """
        Update user data in Firestore
        """
        if not self.initialized:
            return False
        
        try:
            self.db.collection("users").document(uid).update(user_data)
            return True
        except Exception as e:
            print(f"Error updating user: {e}")
            return False 