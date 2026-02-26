"""
Microsoft Graph and Azure AD integration for authentication and data access.

Handles OAuth2/OpenID Connect authentication, SharePoint/OneDrive access, and
user session management.
"""

import asyncio
from typing import Dict, Optional, List, Any
import logging
from datetime import datetime, timedelta

from azure.identity import ClientSecretCredential
from msgraph.core import GraphClient
import msal

logger = logging.getLogger(__name__)


class AzureADAuth:
    """Handles Azure AD (Entra ID) authentication via OAuth2."""
    
    def __init__(
        self,
        tenant_id: str,
        client_id: str,
        client_secret: str,
        redirect_uri: str = "http://localhost:8501",
    ):
        """
        Initialize Azure AD authentication.
        
        Args:
            tenant_id: Azure AD tenant ID
            client_id: Application (client) ID
            client_secret: Client secret
            redirect_uri: Redirect URI for OAuth callback
        """
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authority = f"https://login.microsoftonline.com/{tenant_id}"
        self.scopes = [
            "https://graph.microsoft.com/.default",
        ]
        
        # MSAL client for web app flow
        self.app = msal.PublicClientApplication(
            client_id=client_id,
            authority=self.authority,
        )
    
    def get_auth_url(self) -> str:
        """
        Get the authorization URL for user login.
        
        Returns:
            URL for OAuth authorization
        """
        return self.app.get_authorization_request_url(
            scopes=self.scopes,
            redirect_uri=self.redirect_uri,
        )[0]
    
    def acquire_token_by_code(self, auth_code: str) -> Optional[Dict[str, Any]]:
        """
        Exchange authorization code for access token.
        
        Args:
            auth_code: Authorization code from OAuth callback
            
        Returns:
            Token response dictionary or None if failed
        """
        try:
            result = self.app.acquire_token_by_authorization_code(
                code=auth_code,
                scopes=self.scopes,
                redirect_uri=self.redirect_uri,
            )
            
            if "access_token" in result:
                logger.info("Successfully acquired access token")
                return result
            else:
                logger.error(f"Token acquisition failed: {result.get('error')}")
                return None
        except Exception as e:
            logger.error(f"Error acquiring token: {e}")
            return None
    
    def acquire_token_silent(self, account) -> Optional[Dict[str, Any]]:
        """
        Silently acquire token using cached credentials.
        
        Args:
            account: Account object from MSAL
            
        Returns:
            Token response or None
        """
        try:
            result = self.app.acquire_token_silent(
                scopes=self.scopes,
                account=account,
            )
            
            if result:
                logger.info("Successfully acquired token silently")
                return result
            else:
                logger.warning("Silent token acquisition failed")
                return None
        except Exception as e:
            logger.error(f"Error in silent token acquisition: {e}")
            return None


class GraphAPIClient:
    """Client for Microsoft Graph API calls."""
    
    def __init__(self, access_token: str, api_version: str = "v1.0"):
        """
        Initialize Graph API client.
        
        Args:
            access_token: Azure AD access token
            api_version: Graph API version
        """
        self.access_token = access_token
        self.api_version = api_version
        self.client = GraphClient(credential=self._token_credential(access_token))
    
    @staticmethod
    def _token_credential(access_token: str):
        """Create a credential object from access token."""
        class TokenCredential:
            def __init__(self, token: str):
                self.token = token
            
            def get_token(self, *args, **kwargs):
                class Token:
                    def __init__(self, t):
                        self.token = t
                return Token(self.token)
        
        return TokenCredential(access_token)
    
    async def get_user_profile(self) -> Optional[Dict[str, Any]]:
        """
        Get current user's profile.
        
        Returns:
            User profile dictionary or None
        """
        try:
            result = await asyncio.to_thread(
                self.client.get, "/me"
            )
            return result.json()
        except Exception as e:
            logger.error(f"Error getting user profile: {e}")
            return None
    
    async def list_sharepoint_files(
        self,
        site_id: str,
        folder_path: str = "/root",
    ) -> Optional[List[Dict[str, Any]]]:
        """
        List files in a SharePoint site.
        
        Args:
            site_id: SharePoint site ID
            folder_path: Folder path in site
            
        Returns:
            List of file metadata or None
        """
        try:
            path = f"/sites/{site_id}/drive/root:{folder_path}:/children"
            result = await asyncio.to_thread(
                self.client.get, path
            )
            data = result.json()
            return data.get("value", [])
        except Exception as e:
            logger.error(f"Error listing SharePoint files: {e}")
            return None
    
    async def download_file(
        self,
        drive_id: str,
        item_id: str,
    ) -> Optional[bytes]:
        """
        Download a file from OneDrive/SharePoint.
        
        Args:
            drive_id: Drive ID
            item_id: Item ID of the file
            
        Returns:
            File content as bytes or None
        """
        try:
            path = f"/drives/{drive_id}/items/{item_id}/content"
            result = await asyncio.to_thread(
                self.client.get, path
            )
            return result.content
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            return None
    
    async def upload_file(
        self,
        drive_id: str,
        folder_path: str,
        file_name: str,
        content: bytes,
    ) -> Optional[Dict[str, Any]]:
        """
        Upload a file to OneDrive/SharePoint.
        
        Args:
            drive_id: Drive ID
            folder_path: Folder path
            file_name: Name of file to upload
            content: File content as bytes
            
        Returns:
            Uploaded file metadata or None
        """
        try:
            path = f"/drives/{drive_id}/root:{folder_path}/{file_name}:/content"
            headers = {"Content-Type": "application/octet-stream"}
            result = await asyncio.to_thread(
                self.client.put, path, content=content, headers=headers
            )
            return result.json()
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return None


class SessionManager:
    """Manages user sessions and token refresh."""
    
    def __init__(self, auth: AzureADAuth):
        """
        Initialize session manager.
        
        Args:
            auth: AzureADAuth instance
        """
        self.auth = auth
        self.sessions: Dict[str, Dict[str, Any]] = {}
    
    def create_session(
        self,
        user_id: str,
        token_response: Dict[str, Any],
    ) -> str:
        """
        Create a new session for a user.
        
        Args:
            user_id: User identifier
            token_response: Token response from authentication
            
        Returns:
            Session ID
        """
        import uuid
        session_id = str(uuid.uuid4())
        
        expires_in = token_response.get("expires_in", 3600)
        expires_at = datetime.now() + timedelta(seconds=expires_in)
        
        self.sessions[session_id] = {
            "user_id": user_id,
            "access_token": token_response.get("access_token"),
            "refresh_token": token_response.get("refresh_token"),
            "expires_at": expires_at,
            "created_at": datetime.now(),
        }
        
        logger.info(f"Created session {session_id} for user {user_id}")
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get session by ID.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None
        """
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        
        # Check if token expired
        if session["expires_at"] < datetime.now():
            logger.warning(f"Session {session_id} expired")
            del self.sessions[session_id]
            return None
        
        return session
    
    def invalidate_session(self, session_id: str) -> bool:
        """
        Invalidate a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Invalidated session {session_id}")
            return True
        return False
