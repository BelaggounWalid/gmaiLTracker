#!/usr/bin/env python3
"""
Gmail Tracker - Surveille les nouveaux emails et télécharge les pièces jointes
"""

import os
import base64
import time
from datetime import datetime
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Permissions nécessaires pour lire les emails
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailTracker:
    def __init__(self, output_dir="emails_downloads"):
        """
        Initialise le tracker Gmail
        
        Args:
            output_dir: Dossier où sauvegarder les emails et pièces jointes
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.service = None
        self.last_check_time = None
        
    def authenticate(self):
        """Authentifie l'utilisateur avec Gmail API"""
        creds = None
        
        # Le fichier token.json stocke les tokens d'accès de l'utilisateur
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        
        # Si pas de credentials valides, demander à l'utilisateur de se connecter
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Sauvegarder les credentials pour la prochaine fois
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=creds)
        print("✅ Authentification réussie !")
        
    def get_new_messages(self):
        """Récupère les nouveaux messages depuis la dernière vérification"""
        try:
            # Si c'est la première fois, récupérer seulement les messages non lus
            query = 'is:unread' if self.last_check_time is None else ''
            
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            return messages
            
        except HttpError as error:
            print(f"❌ Erreur lors de la récupération des messages: {error}")
            return []
    
    def get_message_details(self, msg_id):
        """Récupère les détails d'un message spécifique"""
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()
            return message
        except HttpError as error:
            print(f" Erreur lors de la récupération du message {msg_id}: {error}")
            return None
    
    def extract_info(self, message):
        """Extrait les informations importantes d'un email"""
        headers = message['payload']['headers']
        
        subject = ""
        sender = ""
        date = ""
        
        for header in headers:
            if header['name'] == 'Subject':
                subject = header['value']
            elif header['name'] == 'From':
                sender = header['value']
            elif header['name'] == 'Date':
                date = header['value']
        
        return {
            'subject': subject,
            'sender': sender,
            'date': date,
            'id': message['id']
        }
    
    def sanitize_filename(self, name):
        """Nettoie un nom de fichier pour éviter les caractères invalides"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        return name[:100]  # Limite la longueur
    
    def create_email_folder(self, email_info):
        """Crée un dossier pour un email spécifique"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sender_clean = self.sanitize_filename(email_info['sender'].split('<')[0].strip())
        subject_clean = self.sanitize_filename(email_info['subject'])
        
        folder_name = f"{timestamp}_{sender_clean}"
        if subject_clean:
            folder_name += f"_{subject_clean}"
        
        folder_path = self.output_dir / folder_name
        folder_path.mkdir(exist_ok=True)
        
        # Créer un fichier info.txt avec les détails de l'email
        info_file = folder_path / "info.txt"
        with open(info_file, 'w', encoding='utf-8') as f:
            f.write(f"Expéditeur: {email_info['sender']}\n")
            f.write(f"Sujet: {email_info['subject']}\n")
            f.write(f"Date: {email_info['date']}\n")
            f.write(f"ID: {email_info['id']}\n")
        
        return folder_path
    
    def download_attachments(self, message, folder_path):
        """Télécharge toutes les pièces jointes d'un message"""
        attachments_count = 0
        
        def get_attachments(parts):
            nonlocal attachments_count
            for part in parts:
                # Vérifier les parties imbriquées
                if 'parts' in part:
                    get_attachments(part['parts'])
                
                # Si c'est une pièce jointe
                if part.get('filename'):
                    filename = part['filename']
                    
                    if 'attachmentId' in part['body']:
                        attachment_id = part['body']['attachmentId']
                        
                        try:
                            attachment = self.service.users().messages().attachments().get(
                                userId='me',
                                messageId=message['id'],
                                id=attachment_id
                            ).execute()
                            
                            data = attachment['data']
                            file_data = base64.urlsafe_b64decode(data)
                            
                            filepath = folder_path / self.sanitize_filename(filename)
                            
                            with open(filepath, 'wb') as f:
                                f.write(file_data)
                            
                            attachments_count += 1
                            print(f"  📎 Pièce jointe téléchargée: {filename}")
                            
                        except HttpError as error:
                            print(f"  ❌ Erreur lors du téléchargement de {filename}: {error}")
        
        if 'parts' in message['payload']:
            get_attachments(message['payload']['parts'])
        
        return attachments_count
    
    def process_new_emails(self):
        """Traite tous les nouveaux emails"""
        messages = self.get_new_messages()
        
        if not messages:
            print("📭 Aucun nouveau message")
            return 0
        
        print(f"\n📬 {len(messages)} nouveau(x) message(s) trouvé(s)")
        
        processed = 0
        for msg in messages:
            message = self.get_message_details(msg['id'])
            
            if not message:
                continue
            
            email_info = self.extract_info(message)
            print(f"\n📧 Traitement de: {email_info['subject'][:50]}...")
            print(f"   De: {email_info['sender']}")
            
            # Créer le dossier pour cet email
            folder_path = self.create_email_folder(email_info)
            print(f"   📁 Dossier créé: {folder_path.name}")
            
            # Télécharger les pièces jointes
            attachments = self.download_attachments(message, folder_path)
            
            if attachments == 0:
                print(f"   ℹ️  Aucune pièce jointe")
            else:
                print(f"   ✅ {attachments} pièce(s) jointe(s) téléchargée(s)")
            
            processed += 1
        
        self.last_check_time = time.time()
        return processed
    
    def run_once(self):
        """Execute une seule vérification"""
        print("\n" + "="*60)
        print("🔍 Vérification des nouveaux emails...")
        print("="*60)
        
        if not self.service:
            self.authenticate()
        
        count = self.process_new_emails()
        print(f"\n✅ Traitement terminé: {count} email(s) traité(s)")
        print(f"📁 Dossier de sauvegarde: {self.output_dir.absolute()}")
    
    def run_continuous(self, interval=60):
        """
        Surveille continuellement les nouveaux emails
        
        Args:
            interval: Intervalle en secondes entre chaque vérification
        """
        print("\n" + "="*60)
        print("🚀 Démarrage du tracker Gmail")
        print(f"⏰ Vérification toutes les {interval} secondes")
        print("💾 Dossier de sauvegarde:", self.output_dir.absolute())
        print("⌨️  Appuyez sur Ctrl+C pour arrêter")
        print("="*60)
        
        if not self.service:
            self.authenticate()
        
        try:
            while True:
                self.process_new_emails()
                print(f"\n⏳ Prochaine vérification dans {interval} secondes...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n\n👋 Arrêt du tracker. Au revoir !")


def main():
    """Point d'entrée principal"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                   GMAIL TRACKER                           ║
    ║         Surveillez vos emails et téléchargez              ║
    ║              automatiquement les pièces jointes           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # Créer le tracker
    tracker = GmailTracker(output_dir="emails_downloads")
    
    # Choisir le mode
    print("\nChoisissez le mode:")
    print("1. Vérification unique (run once)")
    print("2. Surveillance continue (continuous monitoring)")
    
    choice = input("\nVotre choix (1 ou 2): ").strip()
    
    if choice == "1":
        tracker.run_once()
    elif choice == "2":
        interval = input("\nIntervalle de vérification en secondes (défaut: 60): ").strip()
        interval = int(interval) if interval else 60
        tracker.run_continuous(interval=interval)
    else:
        print("❌ Choix invalide")


if __name__ == "__main__":
    main()

