# WhatsApp Sentiment Analysis API — Production PRD

**Version:** 2.0 (Production-Ready)  
**Author:** Engineering Team  
**Last Updated:** February 2026  
**Status:** Ready for Implementation

---

## Executive Summary

A production-grade API that analyzes WhatsApp customer support conversations to predict churn risk, measure satisfaction, and recommend intervention strategies. Uses a hybrid ML + rules approach for cost-effective, fast, and accurate analysis.

**Business Value:**
- Reduce churn by identifying at-risk customers in real-time
- Improve support quality through actionable insights
- Scale customer success operations with automation
- Generate revenue through tiered API access

---

## Table of Contents

1. [Product Overview](#1-product-overview)
2. [Architecture & Tech Stack](#2-architecture--tech-stack)
3. [Security & Authentication](#3-security--authentication)
4. [Rate Limiting & Abuse Prevention](#4-rate-limiting--abuse-prevention)
5. [Data Privacy & Compliance](#5-data-privacy--compliance)
6. [API Specification](#6-api-specification)
7. [Database Schema](#7-database-schema)
8. [Monitoring & Observability](#8-monitoring--observability)
9. [Error Handling & Resilience](#9-error-handling--resilience)
10. [Deployment & Infrastructure](#10-deployment--infrastructure)
11. [Testing Strategy](#11-testing-strategy)
12. [Pricing & Billing](#12-pricing--billing)
13. [Performance SLAs](#13-performance-slas)
14. [Roadmap](#14-roadmap)

---

## 1. Product Overview

### 1.1 Core Functionality

**Input:** WhatsApp chat export (.txt file)

**Output:** JSON response with:
1. **Satisfaction Score** (1-5 with confidence level)
2. **Churn Risk Assessment** (Low/Medium/High + probability)
3. **Action Priority** (None/Low/Medium/High/Urgent)
4. **Recommended Actions** (specific intervention steps)
5. **Conversation Metrics** (message counts, resolution status)

### 1.2 Key Features

**Phase 1 (MVP - Production Launch):**
- ✅ REST API with JWT authentication
- ✅ Hybrid ML + Rules sentiment analysis
- ✅ Rate limiting per API key
- ✅ Request/response logging
- ✅ Usage analytics dashboard
- ✅ Stripe integration for billing
- ✅ PostgreSQL for data persistence
- ✅ Redis for caching & rate limiting
- ✅ Monitoring with Sentry + Prometheus
- ✅ Auto-scaling infrastructure

**Phase 2 (Post-Launch):**
- 🔮 Batch processing (multiple chats at once)
- 🔮 Webhook notifications
- 🔮 Multi-language support
- 🔮 Historical trend analysis
- 🔮 Team collaboration features

### 1.3 Target Users

- **Primary:** SaaS companies with customer support teams (10-100 agents)
- **Secondary:** E-commerce businesses using WhatsApp Business
- **Tertiary:** Customer success consultancies and agencies

---

## 2. Architecture & Tech Stack

### 2.1 System Architecture

```
┌─────────────┐
│   Client    │
│  (API Key)  │
└──────┬──────┘
       │
       │ HTTPS
       ▼
┌─────────────────────────────────────┐
│       Load Balancer (Nginx)         │
│         + Rate Limiting             │
└──────────────┬──────────────────────┘
               │
       ┌───────┴────────┐
       ▼                ▼
┌─────────────┐  ┌─────────────┐
│   FastAPI   │  │   FastAPI   │
│  Instance 1 │  │  Instance 2 │
└──────┬──────┘  └──────┬──────┘
       │                │
       └────────┬───────┘
                ▼
        ┌──────────────┐
        │    Redis     │
        │ (Cache/RL)   │
        └──────────────┘
                │
        ┌───────┴──────┐
        ▼              ▼
┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │   Celery     │
│   (Primary)  │  │ (Background  │
│              │  │    Jobs)     │
└──────────────┘  └──────────────┘
        │
        ▼
┌──────────────┐
│  S3/Backups  │
└──────────────┘
```

### 2.2 Tech Stack

**Application Layer:**
```yaml
Language: Python 3.11+
Framework: FastAPI 0.109+
ASGI Server: Uvicorn (with Gunicorn workers)
Authentication: JWT (PyJWT + python-jose)
ML Model: HuggingFace Transformers (DistilBERT)
```

**Data Layer:**
```yaml
Primary Database: PostgreSQL 15+ (AWS RDS or Supabase)
Cache & Sessions: Redis 7+ (AWS ElastiCache or Upstash)
Object Storage: AWS S3 (for chat backups, exports)
Message Queue: Celery + Redis (background jobs)
```

**Infrastructure:**
```yaml
Hosting: AWS (EC2 / ECS) or Railway / Render
Load Balancer: AWS ALB or Nginx
Container: Docker + Docker Compose
Orchestration: Kubernetes (optional) or AWS ECS
CDN: CloudFront (for static assets)
```

**Security:**
```yaml
SSL/TLS: Let's Encrypt (auto-renewal)
Secrets Management: AWS Secrets Manager or Vault
Firewall: AWS Security Groups + WAF
DDoS Protection: Cloudflare
Encryption: At-rest (AES-256) + In-transit (TLS 1.3)
```

**Monitoring & Logging:**
```yaml
Error Tracking: Sentry
Metrics: Prometheus + Grafana
Logging: CloudWatch or Datadog
APM: New Relic or Datadog APM
Uptime Monitoring: Pingdom or UptimeRobot
```

**Payment & Billing:**
```yaml
Payment Processor: Stripe
Subscription Management: Stripe Billing
Usage Tracking: Custom (PostgreSQL + Redis)
Invoicing: Stripe Invoicing
```

---

## 3. Security & Authentication

### 3.1 API Key Authentication

**Implementation:**
```python
# Generate API keys with format: sk_live_xxxxx or sk_test_xxxxx
import secrets
import hashlib

def generate_api_key(prefix: str = "sk_live") -> tuple:
    """Generate API key + hash"""
    raw_key = secrets.token_urlsafe(32)
    key = f"{prefix}_{raw_key}"
    key_hash = hashlib.sha256(key.encode()).hexdigest()
    return key, key_hash  # Store hash in DB, return key to user once
```

**Request Format:**
```http
POST /api/v1/analyze-chat
Authorization: Bearer sk_live_abc123xyz...
Content-Type: multipart/form-data
```

**Key Management:**
- Users can generate multiple API keys (e.g., dev, prod, backup)
- Keys can be revoked instantly
- Keys have scopes: `read`, `write`, `admin`
- Keys can have expiration dates
- Failed auth attempts are logged and rate-limited

### 3.2 JWT for Dashboard Access

**Use Case:** Web dashboard for managing API keys, viewing usage

**Flow:**
1. User signs up via email/password
2. Backend generates JWT with 7-day expiration
3. JWT contains: `user_id`, `email`, `plan`, `expires_at`
4. Refresh tokens stored in Redis (30-day expiration)
5. Frontend stores JWT in httpOnly cookie

**JWT Payload:**
```json
{
  "sub": "user_uuid",
  "email": "user@example.com",
  "plan": "pro",
  "iat": 1707926400,
  "exp": 1708531200
}
```

### 3.3 Input Validation & Sanitization

**File Upload Security:**
```python
from fastapi import UploadFile, HTTPException

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = ['.txt']

async def validate_upload(file: UploadFile):
    # Check file size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(413, "File too large (max 5MB)")
    
    # Check extension
    if not file.filename.endswith('.txt'):
        raise HTTPException(400, "Only .txt files allowed")
    
    # Check content type
    if file.content_type not in ['text/plain', 'application/octet-stream']:
        raise HTTPException(400, "Invalid content type")
    
    # Validate UTF-8 encoding
    try:
        text = content.decode('utf-8')
    except UnicodeDecodeError:
        raise HTTPException(400, "File must be UTF-8 encoded")
    
    # Check for malicious content (basic)
    if '<script' in text.lower() or 'javascript:' in text.lower():
        raise HTTPException(400, "File contains suspicious content")
    
    return text
```

### 3.4 SQL Injection Prevention

**Use Parameterized Queries:**
```python
# ❌ NEVER do this
query = f"SELECT * FROM users WHERE email = '{user_input}'"

# ✅ Always use parameterized queries
query = "SELECT * FROM users WHERE email = %s"
cursor.execute(query, (user_input,))
```

**Use ORM (SQLAlchemy):**
```python
from sqlalchemy import select

# Safe by default
stmt = select(User).where(User.email == user_input)
result = session.execute(stmt)
```

### 3.5 Environment Variables & Secrets

**Never commit secrets to Git:**
```bash
# .env (not in Git)
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
JWT_SECRET_KEY=super-secret-key-min-32-chars
STRIPE_SECRET_KEY=sk_live_...
SENTRY_DSN=https://...
```

**Load securely:**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    redis_url: str
    jwt_secret_key: str
    stripe_secret_key: str
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

### 3.6 CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourapp.com",
        "https://dashboard.yourapp.com"
    ],  # Never use "*" in production
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
    max_age=3600
)
```

### 3.7 Security Headers

```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

# Force HTTPS
app.add_middleware(HTTPSRedirectMiddleware)

# Only allow specific hosts
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["api.yourapp.com", "*.yourapp.com"]
)

# Add security headers
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response
```

---

## 4. Rate Limiting & Abuse Prevention

### 4.1 Rate Limit Strategy

**Tiered Limits:**

| Plan | Requests/Min | Requests/Day | Requests/Month | Burst Limit |
|------|--------------|--------------|----------------|-------------|
| **Free** | 2 | 10 | 100 | 5 |
| **Starter** | 10 | 500 | 5,000 | 20 |
| **Pro** | 60 | 10,000 | 100,000 | 100 |
| **Enterprise** | Unlimited | Unlimited | Unlimited | 500 |

### 4.2 Implementation with Redis

```python
import redis
from fastapi import HTTPException, Request
from datetime import datetime, timedelta

redis_client = redis.Redis.from_url(settings.redis_url)

async def rate_limit_check(request: Request, api_key: str):
    """
    Token bucket algorithm for rate limiting
    """
    # Get user's plan
    user = await get_user_by_api_key(api_key)
    
    # Define limits based on plan
    limits = {
        'free': {'per_minute': 2, 'per_day': 10, 'per_month': 100},
        'starter': {'per_minute': 10, 'per_day': 500, 'per_month': 5000},
        'pro': {'per_minute': 60, 'per_day': 10000, 'per_month': 100000},
        'enterprise': {'per_minute': None, 'per_day': None, 'per_month': None}
    }
    
    plan_limits = limits.get(user.plan, limits['free'])
    
    # Check per-minute limit
    if plan_limits['per_minute']:
        key = f"ratelimit:{api_key}:minute"
        current = redis_client.get(key)
        
        if current and int(current) >= plan_limits['per_minute']:
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "Rate limit exceeded",
                    "limit": plan_limits['per_minute'],
                    "window": "1 minute",
                    "retry_after": 60
                }
            )
        
        # Increment counter
        pipe = redis_client.pipeline()
        pipe.incr(key)
        pipe.expire(key, 60)
        pipe.execute()
    
    # Check daily limit
    if plan_limits['per_day']:
        key = f"ratelimit:{api_key}:day"
        current = redis_client.get(key)
        
        if current and int(current) >= plan_limits['per_day']:
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "Daily limit exceeded",
                    "limit": plan_limits['per_day'],
                    "reset_at": get_next_day_start().isoformat()
                }
            )
        
        pipe = redis_client.pipeline()
        pipe.incr(key)
        pipe.expire(key, 86400)  # 24 hours
        pipe.execute()
    
    return True
```

### 4.3 Rate Limit Headers

**Response Headers:**
```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 42
X-RateLimit-Reset: 1707926460
X-RateLimit-Plan: pro
```

**Implementation:**
```python
@app.middleware("http")
async def add_rate_limit_headers(request: Request, call_next):
    response = await call_next(request)
    
    if hasattr(request.state, 'rate_limit_info'):
        info = request.state.rate_limit_info
        response.headers["X-RateLimit-Limit"] = str(info['limit'])
        response.headers["X-RateLimit-Remaining"] = str(info['remaining'])
        response.headers["X-RateLimit-Reset"] = str(info['reset'])
    
    return response
```

### 4.4 IP-Based Brute Force Protection

```python
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_DURATION = 900  # 15 minutes

async def check_failed_attempts(ip_address: str):
    """Block IPs with too many failed auth attempts"""
    key = f"failed_auth:{ip_address}"
    attempts = redis_client.get(key)
    
    if attempts and int(attempts) >= MAX_FAILED_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many failed attempts. Try again in 15 minutes."
        )

async def record_failed_attempt(ip_address: str):
    """Record failed authentication attempt"""
    key = f"failed_auth:{ip_address}"
    pipe = redis_client.pipeline()
    pipe.incr(key)
    pipe.expire(key, LOCKOUT_DURATION)
    pipe.execute()

async def clear_failed_attempts(ip_address: str):
    """Clear failed attempts on successful auth"""
    redis_client.delete(f"failed_auth:{ip_address}")
```

### 4.5 File Upload Rate Limiting

```python
# Separate rate limit for file uploads (more expensive)
UPLOAD_RATE_LIMIT = {
    'free': 5,      # 5 uploads per hour
    'starter': 50,
    'pro': 500,
    'enterprise': None
}

async def check_upload_rate_limit(api_key: str, plan: str):
    limit = UPLOAD_RATE_LIMIT.get(plan)
    
    if limit is None:
        return True
    
    key = f"upload_limit:{api_key}:hour"
    current = redis_client.get(key)
    
    if current and int(current) >= limit:
        raise HTTPException(429, f"Upload limit exceeded: {limit}/hour")
    
    pipe = redis_client.pipeline()
    pipe.incr(key)
    pipe.expire(key, 3600)
    pipe.execute()
```

---

## 5. Data Privacy & Compliance

### 5.1 GDPR Compliance

**Requirements:**
1. ✅ User consent for data processing
2. ✅ Right to access data
3. ✅ Right to deletion (forget me)
4. ✅ Data portability (export)
5. ✅ Data minimization (collect only what's needed)
6. ✅ Encryption at rest and in transit
7. ✅ Data retention policies

**Implementation:**

**Privacy Policy (Required):**
```markdown
# What we collect:
- WhatsApp conversation text (temporarily, for analysis)
- Analysis results (satisfaction scores, churn risk)
- Usage metadata (timestamps, IP addresses)
- Account info (email, name, billing)

# What we DON'T collect:
- Raw audio or media files
- Full conversation history (deleted after analysis)
- Personal identifiable information from chats

# Data retention:
- Chat uploads: Deleted immediately after analysis
- Analysis results: Retained for 90 days
- Account data: Retained until account deletion

# Your rights:
- Access your data: GET /api/v1/user/data
- Delete your data: DELETE /api/v1/user/account
- Export your data: GET /api/v1/user/export
```

**API Endpoints:**

```python
@app.get("/api/v1/user/data")
async def get_user_data(current_user: User = Depends(get_current_user)):
    """GDPR: Right to access"""
    return {
        "account": {
            "email": current_user.email,
            "created_at": current_user.created_at,
            "plan": current_user.plan
        },
        "analyses": await get_user_analyses(current_user.id),
        "api_keys": await get_user_api_keys(current_user.id),
        "usage": await get_usage_stats(current_user.id)
    }

@app.post("/api/v1/user/export")
async def export_user_data(current_user: User = Depends(get_current_user)):
    """GDPR: Right to data portability"""
    data = await get_user_data(current_user)
    
    # Generate JSON export
    export_file = create_json_export(data)
    
    # Upload to S3 with expiring link
    url = await upload_to_s3(export_file, expires_in=3600)
    
    return {"export_url": url, "expires_in": 3600}

@app.delete("/api/v1/user/account")
async def delete_user_account(
    current_user: User = Depends(get_current_user),
    confirmation: str = Body(...)
):
    """GDPR: Right to erasure"""
    if confirmation != "DELETE":
        raise HTTPException(400, "Must confirm deletion")
    
    # Cancel Stripe subscription
    await cancel_subscription(current_user.stripe_customer_id)
    
    # Delete all user data
    await delete_user_analyses(current_user.id)
    await delete_api_keys(current_user.id)
    await delete_user_record(current_user.id)
    
    return {"message": "Account deleted successfully"}
```

### 5.2 Data Encryption

**At Rest:**
```python
# PostgreSQL: Enable transparent data encryption
# AWS RDS: Enable encryption at rest via console
# Backup encryption in S3
s3_client.put_object(
    Bucket='backups',
    Key='backup.sql.gz',
    Body=encrypted_data,
    ServerSideEncryption='AES256'
)
```

**In Transit:**
- Force HTTPS/TLS 1.3 for all connections
- Database connections use SSL
- Redis connections use TLS

**Sensitive Fields:**
```python
from cryptography.fernet import Fernet

# Encrypt API keys before storing
def encrypt_api_key(key: str) -> str:
    cipher = Fernet(settings.encryption_key)
    return cipher.encrypt(key.encode()).decode()

def decrypt_api_key(encrypted_key: str) -> str:
    cipher = Fernet(settings.encryption_key)
    return cipher.decrypt(encrypted_key.encode()).decode()
```

### 5.3 Data Retention Policy

```python
# Automated cleanup job (runs daily)
async def cleanup_old_data():
    """Delete data per retention policy"""
    
    # Delete analyses older than 90 days
    await db.execute("""
        DELETE FROM analyses 
        WHERE created_at < NOW() - INTERVAL '90 days'
    """)
    
    # Delete uploaded files immediately after analysis
    await db.execute("""
        DELETE FROM conversation_uploads
        WHERE status = 'analyzed'
        AND created_at < NOW() - INTERVAL '1 hour'
    """)
    
    # Delete inactive accounts after 2 years
    await db.execute("""
        DELETE FROM users
        WHERE last_login_at < NOW() - INTERVAL '2 years'
        AND plan = 'free'
    """)
```

### 5.4 PII Scrubbing

```python
import re

def scrub_pii_from_chat(text: str) -> str:
    """Remove PII from chat before storing"""
    
    # Email addresses
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    
    # Phone numbers (various formats)
    text = re.sub(r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', '[PHONE]', text)
    text = re.sub(r'\b\+\d{1,3}\s?\d{6,14}\b', '[PHONE]', text)
    
    # Credit card numbers (basic)
    text = re.sub(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[CARD]', text)
    
    # SSN (US)
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[SSN]', text)
    
    return text
```

### 5.5 Audit Logging

```python
class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey('users.id'))
    action = Column(String)  # 'analyze', 'export_data', 'delete_account'
    resource_type = Column(String)  # 'conversation', 'api_key', 'user'
    resource_id = Column(String)
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSONB)  # Additional context

async def log_audit_event(
    user_id: str,
    action: str,
    resource_type: str,
    request: Request,
    **metadata
):
    """Log all sensitive actions"""
    await db.execute(
        insert(AuditLog).values(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            ip_address=request.client.host,
            user_agent=request.headers.get('user-agent'),
            metadata=metadata
        )
    )
```

---

## 6. API Specification

### 6.1 Base URL

```
Production:  https://api.yourapp.com/v1
Staging:     https://api-staging.yourapp.com/v1
Development: http://localhost:8000/api/v1
```

### 6.2 Endpoints

#### **POST /api/v1/analyze-chat**

Analyze a WhatsApp conversation.

**Headers:**
```http
Authorization: Bearer sk_live_xxxxx
Content-Type: multipart/form-data
```

**Request:**
```http
POST /api/v1/analyze-chat
Content-Type: multipart/form-data

file: <whatsapp-export.txt>
```

**Response (200 OK):**
```json
{
  "analysis_id": "uuid",
  "timestamp": "2024-02-14T15:30:00Z",
  "method": "hybrid_ml_rules",
  "satisfaction": {
    "score": 3,
    "confidence": 0.8,
    "sentiment": "neutral",
    "reasoning": [
      "Customer expressed mixed sentiment",
      "Issue appears to be resolved"
    ]
  },
  "churn_risk": {
    "level": "medium",
    "probability": 0.45,
    "signals": ["frustration"]
  },
  "action_required": {
    "priority": "medium",
    "category": "check-in",
    "recommended_actions": [
      "Send satisfaction survey",
      "Monitor for future issues"
    ]
  },
  "conversation_metrics": {
    "total_messages": 15,
    "customer_messages": 8,
    "agent_messages": 7,
    "resolution_achieved": true
  },
  "usage": {
    "requests_remaining_today": 485,
    "requests_remaining_month": 9850
  }
}
```

**Error Responses:**

```json
// 400 Bad Request
{
  "error": {
    "code": "INVALID_FORMAT",
    "message": "File must be a WhatsApp chat export",
    "details": "No valid messages found in file"
  }
}

// 401 Unauthorized
{
  "error": {
    "code": "INVALID_API_KEY",
    "message": "Invalid or expired API key",
    "details": "Please check your API key or generate a new one"
  }
}

// 413 Payload Too Large
{
  "error": {
    "code": "FILE_TOO_LARGE",
    "message": "File size exceeds limit",
    "details": "Maximum file size is 5MB"
  }
}

// 429 Too Many Requests
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Rate limit exceeded",
    "details": {
      "limit": 10,
      "window": "1 minute",
      "retry_after": 45
    }
  }
}

// 500 Internal Server Error
{
  "error": {
    "code": "ANALYSIS_FAILED",
    "message": "Failed to analyze conversation",
    "details": "Please try again or contact support",
    "request_id": "req_abc123"
  }
}
```

#### **GET /api/v1/analyses/{analysis_id}**

Retrieve a previous analysis.

**Headers:**
```http
Authorization: Bearer sk_live_xxxxx
```

**Response (200 OK):**
```json
{
  "analysis_id": "uuid",
  "created_at": "2024-02-14T15:30:00Z",
  "status": "completed",
  "result": { /* same as analyze-chat response */ }
}
```

#### **GET /api/v1/analyses**

List all analyses.

**Query Parameters:**
- `limit` (default: 20, max: 100)
- `offset` (default: 0)
- `start_date` (ISO 8601)
- `end_date` (ISO 8601)
- `churn_risk` (low, medium, high)
- `satisfaction_score` (1-5)

**Response (200 OK):**
```json
{
  "data": [
    {
      "analysis_id": "uuid",
      "created_at": "2024-02-14T15:30:00Z",
      "satisfaction_score": 3,
      "churn_risk": "medium"
    }
  ],
  "pagination": {
    "limit": 20,
    "offset": 0,
    "total": 150,
    "has_more": true
  }
}
```

#### **DELETE /api/v1/analyses/{analysis_id}**

Delete a specific analysis.

**Response (204 No Content)**

#### **GET /api/v1/usage**

Get current usage statistics.

**Response (200 OK):**
```json
{
  "plan": "pro",
  "current_period": {
    "start": "2024-02-01T00:00:00Z",
    "end": "2024-03-01T00:00:00Z"
  },
  "usage": {
    "requests_this_month": 2150,
    "requests_remaining": 97850,
    "requests_limit": 100000
  },
  "rate_limits": {
    "per_minute": 60,
    "per_day": 10000,
    "per_month": 100000
  }
}
```

#### **POST /api/v1/api-keys**

Generate a new API key.

**Request:**
```json
{
  "name": "Production Key",
  "scopes": ["analyze"],
  "expires_at": "2025-12-31T23:59:59Z"  // optional
}
```

**Response (201 Created):**
```json
{
  "api_key": "sk_live_abc123...",
  "key_id": "key_xyz789",
  "name": "Production Key",
  "created_at": "2024-02-14T15:30:00Z",
  "expires_at": "2025-12-31T23:59:59Z",
  "warning": "This key will only be shown once. Store it securely."
}
```

#### **DELETE /api/v1/api-keys/{key_id}**

Revoke an API key.

**Response (204 No Content)**

---

## 7. Database Schema

### 7.1 PostgreSQL Tables

```sql
-- Users (Authentication)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    company_name VARCHAR(255),
    plan VARCHAR(50) DEFAULT 'free' CHECK (plan IN ('free', 'starter', 'pro', 'enterprise')),
    stripe_customer_id VARCHAR(255) UNIQUE,
    stripe_subscription_id VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    last_login_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT true,
    email_verified BOOLEAN DEFAULT false
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_stripe_customer ON users(stripe_customer_id);

-- API Keys
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key_hash VARCHAR(64) UNIQUE NOT NULL,  -- SHA-256 hash of actual key
    key_prefix VARCHAR(20) NOT NULL,       -- First few chars for identification
    name VARCHAR(255),
    scopes TEXT[] DEFAULT ARRAY['analyze'],
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_used_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT true,
    usage_count BIGINT DEFAULT 0
);

CREATE INDEX idx_api_keys_user ON api_keys(user_id);
CREATE INDEX idx_api_keys_hash ON api_keys(key_hash);
CREATE INDEX idx_api_keys_prefix ON api_keys(key_prefix);

-- Conversations (Temporary storage)
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    api_key_id UUID REFERENCES api_keys(id),
    uploaded_at TIMESTAMPTZ DEFAULT NOW(),
    file_name VARCHAR(255),
    file_size_bytes INTEGER,
    message_count INTEGER,
    status VARCHAR(50) DEFAULT 'uploaded' CHECK (status IN ('uploaded', 'processing', 'analyzed', 'failed')),
    deleted_at TIMESTAMPTZ  -- Soft delete, actual deletion after 1 hour
);

CREATE INDEX idx_conversations_user ON conversations(user_id);
CREATE INDEX idx_conversations_status ON conversations(status);
CREATE INDEX idx_conversations_deleted ON conversations(deleted_at) WHERE deleted_at IS NOT NULL;

-- Analyses (Results storage)
CREATE TABLE analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    conversation_id UUID REFERENCES conversations(id) ON DELETE SET NULL,
    api_key_id UUID REFERENCES api_keys(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- Analysis results
    satisfaction_score INTEGER CHECK (satisfaction_score BETWEEN 1 AND 5),
    satisfaction_confidence FLOAT CHECK (satisfaction_confidence BETWEEN 0 AND 1),
    satisfaction_sentiment VARCHAR(50),
    reasoning JSONB,
    
    churn_risk_level VARCHAR(50) CHECK (churn_risk_level IN ('low', 'medium', 'high')),
    churn_probability FLOAT CHECK (churn_probability BETWEEN 0 AND 1),
    churn_signals JSONB,
    
    action_priority VARCHAR(50) CHECK (action_priority IN ('none', 'low', 'medium', 'high', 'urgent')),
    action_category VARCHAR(50),
    recommended_actions JSONB,
    
    conversation_metrics JSONB,
    
    -- Metadata
    processing_time_ms INTEGER,
    model_version VARCHAR(50) DEFAULT 'hybrid_ml_rules_v1',
    
    -- Soft delete
    deleted_at TIMESTAMPTZ
);

CREATE INDEX idx_analyses_user ON analyses(user_id);
CREATE INDEX idx_analyses_created ON analyses(created_at DESC);
CREATE INDEX idx_analyses_churn_risk ON analyses(churn_risk_level);
CREATE INDEX idx_analyses_satisfaction ON analyses(satisfaction_score);
CREATE INDEX idx_analyses_deleted ON analyses(deleted_at) WHERE deleted_at IS NOT NULL;

-- Usage tracking (for billing)
CREATE TABLE usage_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    api_key_id UUID REFERENCES api_keys(id),
    analysis_id UUID REFERENCES analyses(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    endpoint VARCHAR(255),
    response_time_ms INTEGER,
    status_code INTEGER,
    error_message TEXT
);

CREATE INDEX idx_usage_user_date ON usage_records(user_id, created_at DESC);
CREATE INDEX idx_usage_api_key ON usage_records(api_key_id);

-- Audit logs
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100),
    resource_id UUID,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB
);

CREATE INDEX idx_audit_user ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_created ON audit_logs(created_at DESC);

-- Webhooks (future)
CREATE TABLE webhooks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    url VARCHAR(2048) NOT NULL,
    events TEXT[] NOT NULL,  -- ['analysis.completed', 'churn_risk.high']
    secret VARCHAR(255) NOT NULL,  -- For HMAC verification
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_triggered_at TIMESTAMPTZ,
    failure_count INTEGER DEFAULT 0
);

CREATE INDEX idx_webhooks_user ON webhooks(user_id);
```

### 7.2 Redis Keys Structure

```
# Rate limiting
ratelimit:{api_key}:minute      TTL: 60s
ratelimit:{api_key}:day          TTL: 86400s
ratelimit:{api_key}:month        TTL: 2592000s

# Failed auth attempts
failed_auth:{ip_address}         TTL: 900s (15 minutes)

# Upload rate limiting
upload_limit:{api_key}:hour      TTL: 3600s

# Session tokens (JWT refresh)
session:{user_id}:{token_id}     TTL: 2592000s (30 days)

# Cache
cache:analysis:{analysis_id}     TTL: 3600s
cache:usage:{user_id}            TTL: 300s

# Background job queue (Celery)
celery:task:{task_id}
celery:result:{task_id}
```

---

## 8. Monitoring & Observability

### 8.1 Metrics to Track (Prometheus)

**Application Metrics:**
```python
from prometheus_client import Counter, Histogram, Gauge

# Request metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

http_request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Analysis metrics
analyses_total = Counter(
    'analyses_total',
    'Total analyses performed',
    ['status']  # success, error
)

analysis_duration = Histogram(
    'analysis_duration_seconds',
    'Time to complete analysis'
)

satisfaction_scores = Histogram(
    'satisfaction_scores',
    'Distribution of satisfaction scores',
    buckets=[1, 2, 3, 4, 5]
)

churn_risk_distribution = Counter(
    'churn_risk_distribution',
    'Distribution of churn risk levels',
    ['level']  # low, medium, high
)

# System metrics
active_users = Gauge('active_users', 'Number of active users')
api_keys_active = Gauge('api_keys_active', 'Number of active API keys')

# ML model metrics
model_inference_time = Histogram(
    'model_inference_time_seconds',
    'ML model inference time'
)

# Rate limiting
rate_limit_exceeded = Counter(
    'rate_limit_exceeded_total',
    'Rate limit exceeded count',
    ['plan']
)
```

**Usage in code:**
```python
@app.post("/api/v1/analyze-chat")
@http_request_duration.time()
async def analyze_chat(file: UploadFile, current_user: User = Depends()):
    start_time = time.time()
    
    try:
        result = await perform_analysis(file)
        
        http_requests_total.labels(
            method='POST',
            endpoint='/analyze-chat',
            status=200
        ).inc()
        
        analyses_total.labels(status='success').inc()
        satisfaction_scores.observe(result['satisfaction']['score'])
        churn_risk_distribution.labels(
            level=result['churn_risk']['level']
        ).inc()
        
        return result
        
    except Exception as e:
        analyses_total.labels(status='error').inc()
        raise
    finally:
        duration = time.time() - start_time
        analysis_duration.observe(duration)
```

### 8.2 Logging Strategy

**Structured JSON Logging:**
```python
import structlog

logger = structlog.get_logger()

@app.post("/api/v1/analyze-chat")
async def analyze_chat(file: UploadFile, request: Request, user: User):
    logger.info(
        "analysis_started",
        user_id=user.id,
        api_key_prefix=request.state.api_key_prefix,
        file_name=file.filename,
        file_size=file.size,
        ip_address=request.client.host
    )
    
    try:
        result = await perform_analysis(file)
        
        logger.info(
            "analysis_completed",
            user_id=user.id,
            analysis_id=result['analysis_id'],
            satisfaction_score=result['satisfaction']['score'],
            churn_risk=result['churn_risk']['level'],
            processing_time_ms=result['processing_time']
        )
        
        return result
        
    except Exception as e:
        logger.error(
            "analysis_failed",
            user_id=user.id,
            error=str(e),
            error_type=type(e).__name__,
            traceback=traceback.format_exc()
        )
        raise
```

**Log Levels:**
- **DEBUG:** Development debugging
- **INFO:** Normal operations (requests, analyses completed)
- **WARNING:** Degraded performance, rate limits hit
- **ERROR:** Failed requests, exceptions
- **CRITICAL:** Service outages, database failures

### 8.3 Error Tracking (Sentry)

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=settings.sentry_dsn,
    environment=settings.environment,  # production, staging, dev
    traces_sample_rate=0.1,  # 10% of transactions
    profiles_sample_rate=0.1,
    integrations=[
        FastApiIntegration(),
    ],
    before_send=scrub_sensitive_data  # Remove PII
)

def scrub_sensitive_data(event, hint):
    """Remove sensitive data before sending to Sentry"""
    if 'request' in event:
        # Scrub auth headers
        if 'headers' in event['request']:
            event['request']['headers'].pop('Authorization', None)
        
        # Scrub file content
        if 'data' in event['request']:
            if 'file' in event['request']['data']:
                event['request']['data']['file'] = '[REDACTED]'
    
    return event
```

### 8.4 Alerting Rules

**PagerDuty / Opsgenie Alerts:**

```yaml
# Critical Alerts (immediate)
- alert: APIDowntime
  expr: up{job="api"} == 0
  for: 2m
  severity: critical
  
- alert: HighErrorRate
  expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
  for: 5m
  severity: critical
  
- alert: DatabaseDown
  expr: pg_up{instance="primary"} == 0
  for: 1m
  severity: critical

# Warning Alerts (15 min delay)
- alert: HighLatency
  expr: histogram_quantile(0.95, http_request_duration_seconds) > 5
  for: 10m
  severity: warning
  
- alert: HighMemoryUsage
  expr: container_memory_usage_bytes / container_spec_memory_limit_bytes > 0.85
  for: 10m
  severity: warning

# Info Alerts (email only)
- alert: RateLimitSpike
  expr: rate(rate_limit_exceeded_total[10m]) > 100
  for: 30m
  severity: info
```

### 8.5 Health Checks

```python
from fastapi import status

@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Basic health check"""
    return {"status": "ok"}

@app.get("/health/ready", status_code=status.HTTP_200_OK)
async def readiness_check():
    """Readiness check (can serve traffic)"""
    
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "ml_model": check_ml_model_loaded()
    }
    
    if not all(checks.values()):
        raise HTTPException(
            status_code=503,
            detail={"status": "not_ready", "checks": checks}
        )
    
    return {"status": "ready", "checks": checks}

@app.get("/health/live", status_code=status.HTTP_200_OK)
async def liveness_check():
    """Liveness check (process alive)"""
    return {"status": "alive"}

async def check_database() -> bool:
    try:
        await db.execute("SELECT 1")
        return True
    except Exception:
        return False

async def check_redis() -> bool:
    try:
        redis_client.ping()
        return True
    except Exception:
        return False

def check_ml_model_loaded() -> bool:
    return sentiment_analyzer is not None
```

---

## 9. Error Handling & Resilience

### 9.1 Global Exception Handler

```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler"""
    
    # Log error to Sentry
    sentry_sdk.capture_exception(exc)
    
    # Log error
    logger.error(
        "unhandled_exception",
        error=str(exc),
        error_type=type(exc).__name__,
        path=request.url.path,
        method=request.method
    )
    
    # Generate request ID for tracking
    request_id = str(uuid.uuid4())
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "request_id": request_id,
                "support": "Contact support@yourapp.com with this request_id"
            }
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request parameters",
                "details": exc.errors()
            }
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.detail.get('code', 'HTTP_ERROR') if isinstance(exc.detail, dict) else 'HTTP_ERROR',
                "message": exc.detail if isinstance(exc.detail, str) else exc.detail.get('message', 'Error occurred'),
                "details": exc.detail if isinstance(exc.detail, dict) else None
            }
        }
    )
```

### 9.2 Circuit Breaker (External Services)

```python
from pybreaker import CircuitBreaker

# Circuit breaker for Stripe API
stripe_breaker = CircuitBreaker(
    fail_max=5,
    timeout_duration=60,
    name="stripe_api"
)

@stripe_breaker
async def create_stripe_subscription(customer_id: str, price_id: str):
    """Create subscription with circuit breaker"""
    try:
        subscription = stripe.Subscription.create(
            customer=customer_id,
            items=[{"price": price_id}]
        )
        return subscription
    except stripe.error.StripeError as e:
        logger.error("stripe_api_error", error=str(e))
        raise

# Fallback when circuit is open
@stripe_breaker.on_open
async def stripe_fallback(customer_id: str, price_id: str):
    """Fallback when Stripe is unavailable"""
    logger.warning("stripe_circuit_open", customer_id=customer_id)
    
    # Queue for retry
    await queue_stripe_subscription_creation(customer_id, price_id)
    
    return {
        "status": "pending",
        "message": "Subscription will be created shortly"
    }
```

### 9.3 Retry Logic

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True
)
async def fetch_from_database(query: str):
    """Retry database queries with exponential backoff"""
    return await db.execute(query)

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=1, max=30)
)
async def send_webhook(url: str, payload: dict):
    """Retry webhook delivery"""
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, timeout=10)
        response.raise_for_status()
```

### 9.4 Graceful Degradation

```python
async def analyze_with_fallback(messages: List[dict]):
    """Analyze with fallback if ML model fails"""
    
    try:
        # Try ML-based analysis
        return await analyze_with_ml(messages)
        
    except Exception as e:
        logger.warning(
            "ml_analysis_failed_fallback_to_rules",
            error=str(e)
        )
        
        # Fallback to rules-only analysis
        return await analyze_with_rules_only(messages)

async def analyze_with_rules_only(messages: List[dict]):
    """Pure rules-based analysis (no ML)"""
    intents = detect_intents(messages)
    
    # Simple scoring based on keywords only
    if 'churn_threat' in intents:
        satisfaction_score = 1
        churn_risk = 'high'
    elif 'frustration' in intents:
        satisfaction_score = 2
        churn_risk = 'medium'
    elif 'satisfaction' in intents:
        satisfaction_score = 5
        churn_risk = 'low'
    else:
        satisfaction_score = 3
        churn_risk = 'medium'
    
    return {
        "satisfaction_score": satisfaction_score,
        "churn_risk": churn_risk,
        "method": "rules_only_fallback"
    }
```

---

## 10. Deployment & Infrastructure

### 10.1 Docker Configuration

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download ML model at build time (faster startup)
RUN python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english')"

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/whatsapp_sentiment
      - REDIS_URL=redis://redis:6379
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
      - STRIPE_SECRET_KEY=${STRIPE_SECRET_KEY}
    depends_on:
      - db
      - redis
    restart: unless-stopped
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=whatsapp_sentiment
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus_data:/prometheus
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_PASSWORD}
    volumes:
      - grafana_data:/var/lib/grafana
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
  prometheus_data:
  grafana_data:
```

### 10.2 Nginx Configuration

```nginx
# /etc/nginx/nginx.conf

upstream api_backend {
    least_conn;
    server api:8000 max_fails=3 fail_timeout=30s;
}

# Rate limiting zones
limit_req_zone $binary_remote_addr zone=general:10m rate=100r/m;
limit_req_zone $http_authorization zone=api_key:10m rate=60r/m;

# Connection limiting
limit_conn_zone $binary_remote_addr zone=addr:10m;

server {
    listen 80;
    server_name api.yourapp.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourapp.com;
    
    # SSL configuration
    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Security headers
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # Max request size (for file uploads)
    client_max_body_size 10M;
    
    # Timeouts
    proxy_connect_timeout 60s;
    proxy_send_timeout 60s;
    proxy_read_timeout 60s;
    
    # Rate limiting
    limit_req zone=general burst=20 nodelay;
    limit_conn addr 10;
    
    location / {
        proxy_pass http://api_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # CORS headers (if needed)
        add_header Access-Control-Allow-Origin "https://dashboard.yourapp.com" always;
        add_header Access-Control-Allow-Methods "GET, POST, DELETE, OPTIONS" always;
        add_header Access-Control-Allow-Headers "Authorization, Content-Type" always;
        
        if ($request_method = 'OPTIONS') {
            return 204;
        }
    }
    
    # Health check (no rate limit)
    location /health {
        proxy_pass http://api_backend;
        access_log off;
    }
    
    # Metrics endpoint (restricted)
    location /metrics {
        allow 10.0.0.0/8;  # Internal network only
        deny all;
        proxy_pass http://api_backend;
    }
}
```

### 10.3 Kubernetes Deployment (Optional)

**deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: whatsapp-sentiment-api
  labels:
    app: api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
      - name: api
        image: yourregistry/whatsapp-sentiment-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: redis-url
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health/live
            port: 8000
          initialDelaySeconds: 60
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health/ready
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: api-service
spec:
  selector:
    app: api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: whatsapp-sentiment-api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### 10.4 CI/CD Pipeline (GitHub Actions)

**.github/workflows/deploy.yml:**
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      
      - name: Run tests
        run: pytest --cov=. --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: '.'
          format: 'sarif'
          output: 'trivy-results.sarif'
      
      - name: Upload to GitHub Security
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: 'trivy-results.sarif'

  build-and-push:
    needs: [test, security-scan]
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@v3
      
      - name: Log in to Container Registry
        uses: docker/login-action@v2
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      
      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v4
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
      
      - name: Build and push Docker image
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Railway
        run: |
          curl -X POST ${{ secrets.RAILWAY_WEBHOOK_URL }} \
            -H "Content-Type: application/json" \
            -d '{"image": "${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest"}'
      
      - name: Notify Slack
        uses: slackapi/slack-github-action@v1
        with:
          webhook-url: ${{ secrets.SLACK_WEBHOOK }}
          payload: |
            {
              "text": "✅ Deployment successful: ${{ github.sha }}"
            }
```

### 10.5 Database Migrations

**Alembic configuration:**
```bash
# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "add_api_keys_table"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

**Migration script example:**
```python
# alembic/versions/001_add_api_keys.py

from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'api_keys',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('key_hash', sa.String(64), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index('idx_api_keys_hash', 'api_keys', ['key_hash'])

def downgrade():
    op.drop_index('idx_api_keys_hash')
    op.drop_table('api_keys')
```

---

## 11. Testing Strategy

### 11.1 Unit Tests

```python
# tests/test_sentiment_analysis.py

import pytest
from main import analyze_sentiment, calculate_satisfaction_score

def test_positive_sentiment():
    messages = [
        {"role": "customer", "text": "Thank you so much! This is perfect!"}
    ]
    sentiments, pos_ratio, neg_ratio = analyze_sentiment(messages)
    
    assert pos_ratio > 0.8
    assert neg_ratio < 0.2

def test_negative_sentiment():
    messages = [
        {"role": "customer", "text": "This is terrible! I want a refund!"}
    ]
    sentiments, pos_ratio, neg_ratio = analyze_sentiment(messages)
    
    assert pos_ratio < 0.2
    assert neg_ratio > 0.8

def test_satisfaction_score_high_churn():
    score = calculate_satisfaction_score(
        positive_ratio=0.1,
        intents={'churn_threat': 1, 'frustration': 1},
        message_count=10
    )
    
    assert score <= 2

def test_satisfaction_score_satisfied():
    score = calculate_satisfaction_score(
        positive_ratio=0.9,
        intents={'satisfaction': 1},
        message_count=8
    )
    
    assert score >= 4
```

### 11.2 Integration Tests

```python
# tests/test_api.py

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.fixture
def auth_headers():
    return {"Authorization": "Bearer test_api_key"}

def test_analyze_chat_success(auth_headers):
    with open("tests/fixtures/sample_chat.txt", "rb") as f:
        response = client.post(
            "/api/v1/analyze-chat",
            files={"file": ("chat.txt", f, "text/plain")},
            headers=auth_headers
        )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "analysis_id" in data
    assert "satisfaction" in data
    assert data["satisfaction"]["score"] >= 1
    assert data["satisfaction"]["score"] <= 5

def test_analyze_chat_invalid_file(auth_headers):
    response = client.post(
        "/api/v1/analyze-chat",
        files={"file": ("test.txt", b"invalid content", "text/plain")},
        headers=auth_headers
    )
    
    assert response.status_code == 400
    assert "error" in response.json()

def test_analyze_chat_no_auth():
    response = client.post(
        "/api/v1/analyze-chat",
        files={"file": ("chat.txt", b"content", "text/plain")}
    )
    
    assert response.status_code == 401

def test_rate_limiting(auth_headers):
    # Make requests until rate limit
    for _ in range(100):
        client.get("/api/v1/usage", headers=auth_headers)
    
    response = client.get("/api/v1/usage", headers=auth_headers)
    assert response.status_code == 429
```

### 11.3 Load Testing (Locust)

```python
# locustfile.py

from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Setup API key"""
        self.headers = {
            "Authorization": "Bearer test_api_key"
        }
    
    @task(10)
    def analyze_chat(self):
        """Most common operation"""
        with open("sample_chat.txt", "rb") as f:
            self.client.post(
                "/api/v1/analyze-chat",
                files={"file": ("chat.txt", f)},
                headers=self.headers
            )
    
    @task(2)
    def get_usage(self):
        """Check usage stats"""
        self.client.get(
            "/api/v1/usage",
            headers=self.headers
        )
    
    @task(1)
    def list_analyses(self):
        """List previous analyses"""
        self.client.get(
            "/api/v1/analyses?limit=20",
            headers=self.headers
        )
```

Run load test:
```bash
locust -f locustfile.py --host https://api.yourapp.com
```

### 11.4 Security Testing

```bash
# SQL injection testing
sqlmap -u "https://api.yourapp.com/api/v1/analyses?id=1" \
       --cookie="Authorization=Bearer test_key"

# API fuzzing
wfuzz -c -z file,wordlist.txt \
      -H "Authorization: Bearer test_key" \
      https://api.yourapp.com/api/v1/FUZZ

# SSL/TLS testing
testssl.sh https://api.yourapp.com

# OWASP ZAP scan
zap-cli quick-scan https://api.yourapp.com
```

---

## 12. Pricing & Billing

### 12.1 Pricing Tiers

| Feature | Free | Starter | Pro | Enterprise |
|---------|------|---------|-----|------------|
| **Price** | $0/month | $49/month | $149/month | Custom |
| **Analyses/month** | 100 | 5,000 | 100,000 | Unlimited |
| **Rate limit** | 10/day | 500/day | 10K/day | Custom |
| **API keys** | 1 | 3 | 10 | Unlimited |
| **Data retention** | 7 days | 90 days | 1 year | Custom |
| **Support** | Community | Email | Priority | Dedicated |
| **SLA** | None | 99% | 99.9% | 99.99% |
| **Webhooks** | ❌ | ❌ | ✅ | ✅ |
| **Team members** | 1 | 3 | 10 | Unlimited |
| **Custom models** | ❌ | ❌ | ❌ | ✅ |

### 12.2 Stripe Integration

```python
import stripe

stripe.api_key = settings.stripe_secret_key

async def create_customer(user: User):
    """Create Stripe customer"""
    customer = stripe.Customer.create(
        email=user.email,
        name=user.full_name,
        metadata={"user_id": str(user.id)}
    )
    
    await db.execute(
        "UPDATE users SET stripe_customer_id = %s WHERE id = %s",
        (customer.id, user.id)
    )
    
    return customer

async def create_subscription(user: User, price_id: str):
    """Create subscription"""
    subscription = stripe.Subscription.create(
        customer=user.stripe_customer_id,
        items=[{"price": price_id}],
        payment_behavior="default_incomplete",
        expand=["latest_invoice.payment_intent"]
    )
    
    await db.execute(
        "UPDATE users SET stripe_subscription_id = %s, plan = %s WHERE id = %s",
        (subscription.id, get_plan_from_price_id(price_id), user.id)
    )
    
    return subscription

@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(400, "Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(400, "Invalid signature")
    
    # Handle events
    if event["type"] == "customer.subscription.deleted":
        await handle_subscription_deleted(event["data"]["object"])
    elif event["type"] == "customer.subscription.updated":
        await handle_subscription_updated(event["data"]["object"])
    elif event["type"] == "invoice.payment_failed":
        await handle_payment_failed(event["data"]["object"])
    
    return {"status": "success"}
```

### 12.3 Usage-Based Billing

```python
async def track_usage(user_id: str, analysis_id: str):
    """Track usage for billing"""
    
    # Increment usage counter
    await db.execute("""
        INSERT INTO usage_records (user_id, analysis_id, created_at)
        VALUES (%s, %s, NOW())
    """, (user_id, analysis_id))
    
    # Check if approaching limit
    usage = await get_monthly_usage(user_id)
    plan_limit = await get_plan_limit(user_id)
    
    if usage >= plan_limit * 0.8:  # 80% threshold
        await send_usage_warning_email(user_id, usage, plan_limit)
    
    if usage >= plan_limit:
        await send_limit_reached_email(user_id)
        # Block further requests (enforced by rate limiter)

async def get_monthly_usage(user_id: str) -> int:
    """Get current month's usage"""
    result = await db.execute("""
        SELECT COUNT(*) FROM usage_records
        WHERE user_id = %s
        AND created_at >= date_trunc('month', NOW())
    """, (user_id,))
    
    return result.scalar()
```

---

## 13. Performance SLAs

### 13.1 Service Level Agreements

| Plan | Uptime SLA | Response Time (P95) | Support Response |
|------|------------|---------------------|------------------|
| **Free** | Best effort | <10s | Community |
| **Starter** | 99% | <5s | 48 hours |
| **Pro** | 99.9% | <3s | 12 hours |
| **Enterprise** | 99.99% | <2s | 2 hours |

### 13.2 Performance Targets

**API Response Times:**
- P50: <1.5 seconds
- P95: <3 seconds
- P99: <5 seconds

**Database Queries:**
- P95: <100ms
- P99: <500ms

**ML Model Inference:**
- Average: <500ms
- P95: <1000ms

**File Upload Processing:**
- P95: <2 seconds (for 50-message chat)

---

## 14. Roadmap

### Phase 1: Production Launch (Month 1-2)
- ✅ Core API with authentication
- ✅ Stripe billing integration
- ✅ Monitoring & alerting
- ✅ Documentation
- ✅ Security audit
- ✅ Load testing
- ✅ Production deployment

### Phase 2: Feature Expansion (Month 3-4)
- 🔮 Batch processing API
- 🔮 Webhooks for real-time notifications
- 🔮 Dashboard UI (analytics, API keys)
- 🔮 Team collaboration features
- 🔮 Multi-language support (Spanish, Portuguese)

### Phase 3: Advanced Analytics (Month 5-6)
- 🔮 Historical trend analysis
- 🔮 Agent performance scoring
- 🔮 Custom churn risk thresholds
- 🔮 Export reports (PDF, CSV)
- 🔮 Slack/Teams integrations

### Phase 4: Enterprise (Month 7-12)
- 🔮 Fine-tuned models per customer
- 🔮 On-premise deployment option
- 🔮 SSO/SAML authentication
- 🔮 Custom SLAs & support
- 🔮 Dedicated infrastructure

---

## Appendix

### A. Environment Variables

```bash
# Required
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379
JWT_SECRET_KEY=your-secret-key-min-32-chars
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Optional
SENTRY_DSN=https://...
ENVIRONMENT=production  # production, staging, development
LOG_LEVEL=INFO
API_HOST=0.0.0.0
API_PORT=8000
```

### B. API Rate Limits Reference

```python
RATE_LIMITS = {
    'free': {
        'requests_per_minute': 2,
        'requests_per_day': 10,
        'requests_per_month': 100,
        'burst_limit': 5
    },
    'starter': {
        'requests_per_minute': 10,
        'requests_per_day': 500,
        'requests_per_month': 5000,
        'burst_limit': 20
    },
    'pro': {
        'requests_per_minute': 60,
        'requests_per_day': 10000,
        'requests_per_month': 100000,
        'burst_limit': 100
    },
    'enterprise': {
        'requests_per_minute': None,  # Unlimited
        'requests_per_day': None,
        'requests_per_month': None,
        'burst_limit': 500
    }
}
```

### C. Security Checklist

- [ ] HTTPS/TLS 1.3 enforced
- [ ] API keys hashed in database
- [ ] Rate limiting implemented
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS prevention (output encoding)
- [ ] CSRF tokens for web dashboard
- [ ] Security headers configured
- [ ] Secrets in environment variables (not code)
- [ ] Database encryption at rest
- [ ] Redis TLS enabled
- [ ] PII scrubbing implemented
- [ ] Audit logging enabled
- [ ] Failed auth attempt tracking
- [ ] CORS properly configured
- [ ] File upload validation
- [ ] Error messages don't leak info
- [ ] GDPR compliance implemented
- [ ] Dependency vulnerability scanning
- [ ] Container security scanning

---

## Summary

This PRD provides a complete blueprint for building and deploying a production-grade WhatsApp Sentiment Analysis API with:

✅ **Security:** API keys, JWT, rate limiting, encryption  
✅ **Reliability:** Error handling, circuit breakers, health checks  
✅ **Scalability:** Auto-scaling, caching, load balancing  
✅ **Observability:** Logging, metrics, alerting, tracing  
✅ **Compliance:** GDPR, data retention, PII scrubbing  
✅ **Billing:** Stripe integration, usage tracking, tiered pricing  
✅ **DevOps:** Docker, CI/CD, monitoring, deployment  

**Ready for production deployment.**
