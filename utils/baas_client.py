"""
Cloud BaaS (Backend-as-a-Service) Client for Tattvya AI.
Integrates Firebase Authentication & Firestore with graceful local SQLite fallback.
Provides:
- 1-Click Google Sign-In & Guest Mode
- User Profile & Personal Statistics
- Cloud Dossier Library (History, Tags, Search)
- Shareable Public Verification Links & Embeddable Truth Badges
"""

import os
import json
import sqlite3
import hashlib
import time
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

LOCAL_BAAS_DB = Path(__file__).resolve().parents[1] / "data" / "baas_local.db"


class UserProfile:
    def __init__(
        self,
        uid: str,
        email: str = "guest@tattvya.local",
        display_name: str = "Guest Explorer",
        photo_url: str = "",
        tier: str = "Guest",
        is_authenticated: bool = False,
        preferred_provider: str = "google",
        preferred_model: str = "gemini-2.5-flash"
    ):
        self.uid = uid
        self.email = email
        self.display_name = display_name
        self.photo_url = photo_url
        self.tier = tier
        self.is_authenticated = is_authenticated
        self.preferred_provider = preferred_provider
        self.preferred_model = preferred_model

    def to_dict(self) -> Dict[str, Any]:
        return {
            "uid": self.uid,
            "email": self.email,
            "display_name": self.display_name,
            "photo_url": self.photo_url,
            "tier": self.tier,
            "is_authenticated": self.is_authenticated,
            "preferred_provider": self.preferred_provider,
            "preferred_model": self.preferred_model
        }


class TattvyaBaaSClient:
    """Universal BaaS client connecting to Firebase or high-speed local store.

    Backend selection:
    - If FIREBASE_PROJECT_ID (or FIREBASE_CREDENTIALS_JSON / GOOGLE_APPLICATION_CREDENTIALS)
      is set AND firebase_admin is installed, uses Cloud Firestore.
    - Otherwise uses local SQLite (zero-config offline fallback).
    """

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or LOCAL_BAAS_DB
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.backend = "local"
        self._firestore = None
        self._firebase_project = os.getenv("FIREBASE_PROJECT_ID", "")
        self._init_firebase_if_configured()
        self._init_local_db()

    def _init_firebase_if_configured(self):
        """Best-effort Firestore init. Never raises — falls back to local."""
        if not self._firebase_project and not os.getenv("FIREBASE_CREDENTIALS_JSON") and not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
            return
        try:
            import firebase_admin
            from firebase_admin import credentials, firestore
            if not firebase_admin._apps:
                cred_json = os.getenv("FIREBASE_CREDENTIALS_JSON", "")
                if cred_json:
                    cred = credentials.Certificate(json.loads(cred_json))
                    firebase_admin.initialize_app(cred, {"projectId": self._firebase_project} if self._firebase_project else None)
                elif os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
                    firebase_admin.initialize_app()
                else:
                    firebase_admin.initialize_app(options={"projectId": self._firebase_project} if self._firebase_project else None)
            self._firestore = firestore.client()
            self.backend = "firestore"
        except Exception:
            self._firestore = None
            self.backend = "local"

    def verify_firebase_id_token(self, id_token: str) -> Optional[Dict[str, Any]]:
        """Verify a Firebase Auth ID token (real Google Sign-In). Returns decoded claims or None."""
        try:
            from firebase_admin import auth as fb_auth
            return fb_auth.verify_id_token(id_token)
        except Exception:
            return None

    def authenticate_with_id_token(self, id_token: str, display_name: str = "", avatar_url: str = "") -> Optional[UserProfile]:
        """Production Google Sign-In: verify ID token issued by Firebase Auth, then upsert profile."""
        claims = self.verify_firebase_id_token(id_token)
        if not claims:
            return None
        uid = f"google_{claims.get('user_id', claims.get('sub', 'unknown'))}"
        profile = UserProfile(
            uid=uid,
            email=claims.get("email", ""),
            display_name=display_name or claims.get("name", "Pro Researcher"),
            photo_url=avatar_url or claims.get("picture", ""),
            tier="Pro Researcher",
            is_authenticated=True,
        )
        self.save_user_profile(profile)
        return profile

    def _init_local_db(self):
        """Initializes local tables for users, dossiers, and public shares."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    uid TEXT PRIMARY KEY,
                    email TEXT,
                    display_name TEXT,
                    photo_url TEXT,
                    tier TEXT,
                    is_authenticated INTEGER,
                    preferred_provider TEXT,
                    preferred_model TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS dossiers (
                    dossier_id TEXT PRIMARY KEY,
                    uid TEXT NOT NULL,
                    claim TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    truth_score REAL,
                    verdict TEXT,
                    data_json TEXT NOT NULL,
                    tag TEXT,
                    is_favorite INTEGER DEFAULT 0,
                    is_public INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (uid) REFERENCES users(uid)
                )
            """)
            conn.commit()

    # --- AUTHENTICATION & SESSIONS ---

    def create_guest_session(self) -> UserProfile:
        """Instantiates an instant guest session requiring zero signup."""
        guest_uid = f"guest_{int(time.time()*1000)}"
        profile = UserProfile(
            uid=guest_uid,
            email="guest@tattvya.local",
            display_name="Guest Researcher",
            tier="Guest Explorer",
            is_authenticated=False
        )
        self.save_user_profile(profile)
        return profile

    def authenticate_google_user(
        self,
        google_id: str,
        email: str,
        name: str,
        avatar_url: str = ""
    ) -> UserProfile:
        """Demo/offline Google login (no network). For production use authenticate_with_id_token()."""
        uid = f"google_{google_id}"
        profile = UserProfile(
            uid=uid,
            email=email,
            display_name=name,
            photo_url=avatar_url,
            tier="Pro Researcher",
            is_authenticated=True
        )
        self.save_user_profile(profile)
        return profile

    def save_user_profile(self, profile: UserProfile):
        """Saves user profile into BaaS storage (Firestore if configured, else SQLite)."""
        if self.backend == "firestore" and self._firestore is not None:
            try:
                self._firestore.collection("users").document(profile.uid).set(profile.to_dict(), merge=True)
                return
            except Exception:
                pass
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO users (
                    uid, email, display_name, photo_url, tier,
                    is_authenticated, preferred_provider, preferred_model
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                profile.uid, profile.email, profile.display_name,
                profile.photo_url, profile.tier, 1 if profile.is_authenticated else 0,
                profile.preferred_provider, profile.preferred_model
            ))
            conn.commit()

    def get_user_profile(self, uid: str) -> Optional[UserProfile]:
        """Fetches user profile by UID (Firestore if configured, else SQLite)."""
        if self.backend == "firestore" and self._firestore is not None:
            try:
                doc = self._firestore.collection("users").document(uid).get()
                if doc.exists:
                    d = doc.to_dict() or {}
                    return UserProfile(
                        uid=d.get("uid", uid), email=d.get("email", ""),
                        display_name=d.get("display_name", "Pro Researcher"),
                        photo_url=d.get("photo_url", ""), tier=d.get("tier", "Pro Researcher"),
                        is_authenticated=d.get("is_authenticated", True),
                        preferred_provider=d.get("preferred_provider", "google"),
                        preferred_model=d.get("preferred_model", "gemini-2.5-flash"),
                    )
            except Exception:
                pass
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE uid = ?", (uid,))
            row = cursor.fetchone()
            if row:
                return UserProfile(
                    uid=row[0], email=row[1], display_name=row[2],
                    photo_url=row[3], tier=row[4], is_authenticated=bool(row[5]),
                    preferred_provider=row[6], preferred_model=row[7]
                )
        return None

    # --- INVESTIGATION DOSSIER LIBRARY ---

    def save_dossier(
        self,
        uid: str,
        claim: str,
        mode: str,
        truth_score: float,
        verdict: str,
        data: Dict[str, Any],
        tag: str = "General",
        is_public: bool = False
    ) -> str:
        """Saves an investigation report into the user's personal cloud library."""
        dossier_id = f"dos_{hashlib.md5(f'{uid}:{claim}:{time.time()}'.encode()).hexdigest()[:10]}"
        data_json = json.dumps(data)
        if self.backend == "firestore" and self._firestore is not None:
            try:
                import datetime
                self._firestore.collection("users").document(uid).collection("dossiers").document(dossier_id).set({
                    "dossier_id": dossier_id, "uid": uid, "claim": claim, "mode": mode,
                    "truth_score": truth_score, "verdict": verdict, "data_json": data_json,
                    "tag": tag, "is_favorite": False, "is_public": is_public,
                    "created_at": datetime.datetime.utcnow().isoformat() + "Z",
                })
                if is_public:
                    self._firestore.collection("public_dossiers").document(dossier_id).set({
                        "dossier_id": dossier_id, "uid": uid, "claim": claim,
                        "truth_score": truth_score, "verdict": verdict, "tag": tag,
                    })
                return dossier_id
            except Exception:
                pass

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO dossiers (
                    dossier_id, uid, claim, mode, truth_score,
                    verdict, data_json, tag, is_favorite, is_public
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """, (
                dossier_id, uid, claim, mode, truth_score,
                verdict, data_json, tag, 1 if is_public else 0
            ))
            conn.commit()

        return dossier_id

    def list_user_dossiers(
        self,
        uid: str,
        tag: Optional[str] = None,
        search_query: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieves and filters saved dossiers for a specific user."""
        if self.backend == "firestore" and self._firestore is not None:
            try:
                q = self._firestore.collection("users").document(uid).collection("dossiers").order_by("created_at", direction="DESCENDING").stream()
                items = []
                for doc in q:
                    d = doc.to_dict() or {}
                    if tag and tag != "All" and d.get("tag") != tag:
                        continue
                    if search_query and search_query.lower() not in str(d.get("claim", "")).lower() and search_query.lower() not in str(d.get("verdict", "")).lower():
                        continue
                    try:
                        d["data"] = json.loads(d.get("data_json", "{}"))
                    except Exception:
                        d["data"] = {}
                    items.append(d)
                return items
            except Exception:
                pass
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            query = "SELECT * FROM dossiers WHERE uid = ?"
            params: List[Any] = [uid]

            if tag and tag != "All":
                query += " AND tag = ?"
                params.append(tag)

            if search_query:
                query += " AND (claim LIKE ? OR verdict LIKE ?)"
                params.extend([f"%{search_query}%", f"%{search_query}%"])

            query += " ORDER BY created_at DESC"
            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [
                {
                    "dossier_id": r["dossier_id"],
                    "claim": r["claim"],
                    "mode": r["mode"],
                    "truth_score": r["truth_score"],
                    "verdict": r["verdict"],
                    "tag": r["tag"],
                    "is_favorite": bool(r["is_favorite"]),
                    "is_public": bool(r["is_public"]),
                    "created_at": r["created_at"],
                    "data": json.loads(r["data_json"])
                }
                for r in rows
            ]

    # --- PUBLIC SHARING & EMBEDDABLE TRUTH BADGES ---

    def make_dossier_public(self, dossier_id: str) -> str:
        """Generates a shareable URL and sets is_public flag."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE dossiers SET is_public = 1 WHERE dossier_id = ?", (dossier_id,))
            conn.commit()
        return f"https://tattvya.web.app/share/{dossier_id}"

    def generate_embed_badge(self, truth_score: float, verdict: str) -> str:
        """Returns an HTML badge snippet to embed on external sites or social media."""
        color = "#10B981" if truth_score >= 70 else ("#EF4444" if truth_score <= 30 else "#F59E0B")
        return f"""<div style="display:inline-flex;align-items:center;background:#0d1117;border:1px solid {color};padding:4px 10px;border-radius:6px;font-family:sans-serif;font-size:12px;color:#fff;">
<span style="font-weight:bold;margin-right:6px;color:{color};">⚖️ TATTVYA AI:</span>
<span style="margin-right:6px;">{verdict}</span>
<span style="background:{color};color:#000;font-weight:bold;padding:1px 5px;border-radius:4px;">{truth_score:.0f}%</span>
</div>"""


# Compatibility for integrations that imported the pre-v4 class name.
VeritasBaaSClient = TattvyaBaaSClient
