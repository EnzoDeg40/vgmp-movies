import mysql.connector
from mysql.connector import Error
from datetime import datetime


def create_connection():
    """Crée une connexion à la base de données MySQL"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            port=3306,
            database='vgmq',
            user='root',
            password='yoyo'
        )
        if connection.is_connected():
            print("Connexion réussie à la base de données MySQL")
            return connection
    except Error as e:
        print(f"Erreur lors de la connexion à MySQL: {e}")
        return None


def insert_game(connection, game_data):
    """
    Insère un jeu dans la table game
    
    Args:
        connection: Connexion MySQL
        game_data: Dictionnaire contenant les données du jeu
            - igdbId (int, requis): ID IGDB unique
            - name (str, requis): Nom du jeu
            - slug (str, requis): Slug du jeu
            - url (str, requis): URL du jeu
            - firstReleaseDate (date, optionnel): Date de première sortie
            - nsfw (bool, optionnel): Si le jeu est NSFW
            - enabled (bool, optionnel): Si le jeu est activé
    
    Returns:
        int: ID du jeu inséré ou None en cas d'erreur
    """
    try:
        cursor = connection.cursor()
        
        # Construction de la requête SQL
        query = """
        INSERT INTO game 
        (igdbId, name, slug, url, firstReleaseDate, nsfw, enabled, createdAt, updatedAt)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        # Préparation des valeurs avec des valeurs par défaut
        now = datetime.now()
        values = (
            game_data['igdbId'],
            game_data['name'],
            game_data['slug'],
            game_data['url'],
            game_data.get('firstReleaseDate'),
            game_data.get('nsfw', False),
            game_data.get('enabled', True),
            now,
            now
        )
        
        cursor.execute(query, values)
        connection.commit()
        
        game_id = cursor.lastrowid
        print(f"Jeu inséré avec succès. ID: {game_id}")
        
        cursor.close()
        return game_id
        
    except Error as e:
        print(f"Erreur lors de l'insertion du jeu: {e}")
        connection.rollback()
        return None


def get_game_by_id(connection, game_id):
    """Récupère un jeu par son ID"""
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM game WHERE id = %s"
        cursor.execute(query, (game_id,))
        game = cursor.fetchone()
        cursor.close()
        return game
    except Error as e:
        print(f"Erreur lors de la récupération du jeu: {e}")
        return None


def get_game_by_igdb_id(connection, igdb_id):
    """Récupère un jeu par son IGDB ID"""
    try:
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM game WHERE igdbId = %s"
        cursor.execute(query, (igdb_id,))
        game = cursor.fetchone()
        cursor.close()
        return game
    except Error as e:
        print(f"Erreur lors de la récupération du jeu: {e}")
        return None


def game_exists(connection, slug):
    """Vérifie si un jeu existe par son slug"""
    try:
        cursor = connection.cursor()
        query = "SELECT COUNT(*) FROM game WHERE slug = %s LIMIT 1"
        cursor.execute(query, (slug,))
        count = cursor.fetchone()[0]
        cursor.close()
        return count > 0
    except Error as e:
        print(f"Erreur lors de la vérification de l'existence du jeu: {e}")
        return False

# Exemple d'utilisation
if __name__ == "__main__":
    # Connexion à la base de données
    conn = create_connection()
    
    if conn:
        # Exemple de données de jeu
        game_example = {
            'igdbId': 999999,
            'name': 'Test Game',
            'slug': 'test-game',
            'url': 'https://musicbrainz.org/release/42cb9592-ef2b-4e9a-a66c-fcf52f4921c4',
            'firstReleaseDate': '2024-01-01',
            'nsfw': False,
            'enabled': True
        }
        
        # Insertion du jeu
        game_id = insert_game(conn, game_example)
        
        if game_id:
            # Récupération du jeu inséré
            game = get_game_by_id(conn, game_id)
            print(f"\nJeu récupéré: {game}")
        
        # Fermeture de la connexion
        conn.close()
        print("\nConnexion fermée")
