import requests
from typing import Optional
import os


class VGMQApi:
    def __init__(self, base_url: str = "http://localhost:3000"):
        self.base_url = base_url
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
    
    def login(self, email: str, password: str, recaptcha: str = "") -> bool:
        """
        Se connecte à l'API et récupère les tokens d'authentification
        
        Args:
            email: Email de l'utilisateur
            password: Mot de passe
            recaptcha: Token recaptcha (optionnel, peut être vide en dev)
            
        Returns:
            bool: True si la connexion réussit, False sinon
        """
        url = f"{self.base_url}/auth/login"
        payload = {
            "email": email,
            "password": password,
            "recaptcha": recaptcha
        }
        
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data.get("accessToken")
            self.refresh_token = data.get("refreshToken")
            
            if self.access_token:
                print("Connexion réussie à l'API")
                return True
            else:
                print("Erreur: tokens non reçus")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la connexion: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Détails de l'erreur: {e.response.text}")
            return False
    
    def refresh_access_token(self) -> bool:
        """
        Rafraîchit le token d'accès en utilisant le refresh token
        
        Returns:
            bool: True si le rafraîchissement réussit, False sinon
        """
        if not self.refresh_token:
            print("Erreur: Pas de refresh token disponible")
            return False
        
        url = f"{self.base_url}/auth/refresh"
        headers = {
            "Authorization": f"Bearer {self.refresh_token}"
        }
        
        try:
            response = requests.post(url, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data.get("accessToken")
            
            if self.access_token:
                print("Token rafraîchi avec succès")
                return True
            else:
                print("Erreur: token non reçu")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors du rafraîchissement du token: {e}")
            return False
    
    def upload_musics(self, game_slug: str, audio_files: list[str]) -> bool:
        """
        Upload des fichiers audio pour un jeu
        
        Args:
            game_slug: Slug du jeu
            audio_files: Liste des chemins des fichiers audio à uploader
            
        Returns:
            bool: True si l'upload réussit, False sinon
        """
        if not self.access_token:
            print("Erreur: Vous devez vous connecter d'abord")
            return False
        
        url = f"{self.base_url}/admin/games/{game_slug}/musics"
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }
        
        # Préparer les fichiers pour l'upload
        files = []
        for file_path in audio_files:
            if not os.path.exists(file_path):
                print(f"Erreur: Le fichier {file_path} n'existe pas")
                continue
            
            if not file_path.endswith('.mp3'):
                print(f"Erreur: Le fichier {file_path} doit être un fichier MP3")
                continue
            
            files.append(
                ('files', (os.path.basename(file_path), open(file_path, 'rb'), 'audio/mpeg'))
            )
        
        if not files:
            print("Erreur: Aucun fichier valide à uploader")
            return False
        
        try:
            response = requests.post(url, headers=headers, files=files)
            response.raise_for_status()
            
            print(f"Upload réussi: {len(files)} fichier(s) uploadé(s)")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de l'upload: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Détails de l'erreur: {e.response.text}")
            return False
        finally:
            # Fermer tous les fichiers ouverts
            for _, file_tuple in files:
                if len(file_tuple) >= 2:
                    file_tuple[1].close()
    
    def get_game(self, slug: str) -> Optional[dict]:
        """
        Récupère les informations d'un jeu
        
        Args:
            slug: Slug du jeu
            
        Returns:
            dict: Informations du jeu ou None en cas d'erreur
        """
        url = f"{self.base_url}/games/{slug}"
        
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la récupération du jeu: {e}")
            return None
    
    def create_album(self, game_slug: str) -> bool:
        """
        Crée un album pour un jeu
        
        Args:
            game_slug: Slug du jeu
            
        Returns:
            bool: True si la création réussit, False sinon
        """
        if not self.access_token:
            print("Erreur: Vous devez vous connecter d'abord")
            return False
        
        url = f"{self.base_url}/admin/games/{game_slug}/create-album"
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }
        
        try:
            response = requests.post(url, headers=headers)
            response.raise_for_status()
            print("Album créé avec succès")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la création de l'album: {e}")
            return False
    
    def generate_albums(self, game_slug: str) -> bool:
        """
        Génère automatiquement les albums à partir des fichiers existants
        
        Args:
            game_slug: Slug du jeu
            
        Returns:
            bool: True si la génération réussit, False sinon
        """
        if not self.access_token:
            print("Erreur: Vous devez vous connecter d'abord")
            return False
        
        url = f"{self.base_url}/admin/games/{game_slug}/generate-albums"
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            print("Albums générés avec succès")
            return True
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la génération des albums: {e}")
            return False


# Exemple d'utilisation
if __name__ == "__main__":
    api = VGMQApi()
    
    # Se connecter
    if api.login("your-email@example.com", "your-password"):
        # Uploader des fichiers audio
        audio_files = ["track1.mp3", "track2.mp3"]
        api.upload_musics("test-game", audio_files)
        
        # Générer les albums
        api.generate_albums("test-game")
