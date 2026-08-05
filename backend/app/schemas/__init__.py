
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.auth import TokenResponse, UserResponse, LoginRequest, RegisterRequest, RefreshRequest
from app.schemas.profile import ProfileRead, ProfileUpdate
from app.schemas.resume import ResumeRead, ResumeUpdate
from app.schemas.job import JobRead, JobFilter, JobMatchRead, CompanyRead
from app.schemas.application import ApplicationRead, ApplicationCreate, ApplicationUpdate
from app.schemas.cover_letter import CoverLetterRead, CoverLetterGenerateRequest, CoverLetterUpdate
from app.schemas.email import EmailRead, EmailUpdate, SyncResult
from app.schemas.notification import NotificationRead
from app.schemas.settings import SettingsRead, SettingsUpdate
from app.schemas.analytics import DashboardStats, AnalyticsOverview
from app.schemas.search import SearchResponse, SearchResultItem
