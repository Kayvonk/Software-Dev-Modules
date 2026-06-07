# Lesson 06 — HTTPS and TLS

## What You'll Learn
How HTTPS secures web traffic, what TLS actually does, and why plain HTTP is dangerous for anything beyond static content.

---

## 1. Why HTTP Is Insecure

Plain HTTP sends everything as readable text. Anyone on the same Wi-Fi network (or an ISP, or a government) can see:

- Your login credentials
- Session cookies (and steal your logged-in session)
- The content of every page you visit
- Form data you submit

This is called a **man-in-the-middle attack** — an attacker positions themselves between you and the server.

---

## 2. What HTTPS Adds

HTTPS = HTTP + TLS (Transport Layer Security)

TLS provides three things:
1. **Encryption** — data is scrambled; only the intended recipient can read it
2. **Authentication** — you verify you're talking to the real server (not an imposter)
3. **Integrity** — you detect if data was tampered with in transit

---

## 3. How TLS Works (Simplified)

### Step 1: Handshake

When your browser connects to `https://example.com`:

1. Browser says: "Hello, I support TLS 1.3, here are my cipher suites"
2. Server replies: "Hello, I'll use AES-256-GCM, here is my certificate"
3. Browser checks: Is this certificate signed by a CA I trust? Is it expired?
4. Both sides derive a **shared session key** using asymmetric cryptography
5. From now on, all traffic is encrypted with that symmetric session key

### Step 2: Symmetric Encryption

The handshake uses **asymmetric** (public/private key) cryptography — slow but needed to securely exchange a key. After that, both sides use **symmetric** encryption (e.g., AES) — fast.

---

## 4. Certificates and Certificate Authorities (CAs)

A **TLS certificate** is a file that proves: "This public key belongs to example.com"

It is signed by a **Certificate Authority (CA)** — a trusted third party (DigiCert, Let's Encrypt, etc.).

Your OS and browser ship with a list of trusted CAs. If a server's certificate is signed by one of them, your browser trusts it.

```
Browser trusts DigiCert
DigiCert signed example.com's certificate
∴ Browser trusts example.com's certificate
```

### Self-Signed Certificates

You can sign your own certificate (free, instant), but browsers will warn users — because there's no CA vouching for you. Used in local development, never in production.

---

## 5. Getting a Free Certificate with Let's Encrypt

[Let's Encrypt](https://letsencrypt.org) is a free, automated CA. The `certbot` tool handles everything:

```bash
# Install certbot (Ubuntu)
sudo apt install certbot python3-certbot-nginx

# Get a certificate for your domain (nginx)
sudo certbot --nginx -d yourdomain.com

# Certbot automatically renews every 90 days via a cron job
```

---

## 6. TLS in Practice: nginx Configuration

```nginx
server {
    listen 80;
    server_name example.com;
    return 301 https://$host$request_uri;  # redirect all HTTP → HTTPS
}

server {
    listen 443 ssl;
    server_name example.com;

    ssl_certificate     /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://localhost:8000;  # forward to your app
    }
}
```

---

## 7. HSTS — Force HTTPS

HTTP Strict Transport Security tells browsers to always use HTTPS for your domain, even if a user types `http://`:

```nginx
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

After a browser sees this header once, it will refuse to connect over HTTP for one year.

---

## 8. Common Mistakes

| Mistake | Fix |
|---------|-----|
| Serving login page over HTTP | Redirect all HTTP → HTTPS |
| Using an expired certificate | Use certbot's auto-renewal |
| Using TLS 1.0 or 1.1 | Require TLS 1.2+ in config |
| Mixed content (HTTPS page loading HTTP resources) | Update all asset URLs to HTTPS |
| Not validating certificates in API clients | Never use `verify=False` in production |

---

## 9. Inspecting TLS in Practice

```bash
# Check a site's certificate details
openssl s_client -connect example.com:443 -showcerts

# Test what TLS versions a server supports
nmap --script ssl-enum-ciphers -p 443 example.com

# Check expiry date
echo | openssl s_client -connect example.com:443 2>/dev/null | openssl x509 -noout -dates
```

---

## Key Takeaways

- HTTP is plaintext — never use it for anything with user data
- TLS encrypts traffic, authenticates servers, and ensures integrity
- Certificates are issued by CAs; Let's Encrypt makes them free and automatic
- Always redirect HTTP to HTTPS; add HSTS headers after you've confirmed HTTPS works
- Never disable certificate verification in production code (`verify=False`, `InsecureRequestWarning`)
