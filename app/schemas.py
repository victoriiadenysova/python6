from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ── Auth / User schemas ──────────────────────────────────────────────

class UserCreate(BaseModel):
    """
    Schema for creating a new user account.
    """
    username: str = Field(..., min_length=2, max_length=150, description="The display name of the user.")
    email: EmailStr = Field(..., description="The unique email address of the user.")
    password: str = Field(..., min_length=6, max_length=128, description="The password for the user account.")


class UserLogin(BaseModel):
    """
    Schema for user authentication/login.
    """
    email: EmailStr = Field(..., description="The user's registered email address.")
    password: str = Field(..., description="The user's password.")


class UserResponse(BaseModel):
    """
    Schema for returning user details in API responses.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="The unique primary key ID.")
    username: str = Field(..., description="The display username.")
    email: str = Field(..., description="The email address.")
    is_verified: bool = Field(..., description="Verification status of the email.")
    avatar_url: str | None = Field(None, description="URL of the user's avatar.")
    role: str = Field(..., description="The user access role (e.g., 'user', 'admin').")
    created_at: datetime = Field(..., description="Timestamp of when the user was created.")


class TokenResponse(BaseModel):
    """
    Schema containing access and refresh tokens after successful login.
    """
    access_token: str = Field(..., description="The short-lived access JWT token.")
    refresh_token: str = Field(..., description="The long-lived refresh JWT token.")
    token_type: str = Field("bearer", description="The token authentication type (bearer).")


class TokenRefreshRequest(BaseModel):
    """
    Schema containing the refresh token to obtain a new access token.
    """
    refresh_token: str = Field(..., description="The valid refresh JWT token.")


class MessageResponse(BaseModel):
    """
    General purpose messaging schema for API responses.
    """
    message: str = Field(..., description="The response status message description.")


class PasswordResetRequest(BaseModel):
    """
    Schema for requesting a password reset link.
    """
    email: EmailStr = Field(..., description="The email address associated with the account to reset.")


class PasswordResetConfirm(BaseModel):
    """
    Schema for confirming a password reset using the token and providing the new password.
    """
    token: str = Field(..., description="The secure verification token sent via email.")
    new_password: str = Field(..., min_length=6, max_length=128, description="The new password to set.")


# ── Contact schemas ───────────────────────────────────────────────────

class ContactBase(BaseModel):
    """
    Base schema for contact fields.
    """
    first_name: str = Field(..., min_length=1, max_length=100, description="First name of the contact.")
    last_name: str = Field(..., min_length=1, max_length=100, description="Last name of the contact.")
    email: EmailStr = Field(..., description="Email address of the contact.")
    phone: str = Field(..., min_length=1, max_length=50, description="Phone number of the contact.")
    birthday: date = Field(..., description="Date of birth of the contact.")
    additional_data: str | None = Field(None, description="Optional extra details/notes about the contact.")


class ContactCreate(ContactBase):
    """
    Schema for creating a contact.
    """
    pass


class ContactUpdate(BaseModel):
    """
    Schema for updating fields of an existing contact.
    """
    first_name: str | None = Field(None, min_length=1, max_length=100, description="First name of the contact.")
    last_name: str | None = Field(None, min_length=1, max_length=100, description="Last name of the contact.")
    email: EmailStr | None = Field(None, description="Email address of the contact.")
    phone: str | None = Field(None, min_length=1, max_length=50, description="Phone number of the contact.")
    birthday: date | None = Field(None, description="Date of birth of the contact.")
    additional_data: str | None = Field(None, description="Optional extra details/notes about the contact.")


class ContactResponse(ContactBase):
    """
    Schema for returning contact details.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Unique contact ID in the database.")
